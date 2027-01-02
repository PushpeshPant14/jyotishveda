"""Generic Multi-Provider Grounded AI Integration.

Supports:
- OpenRouter (default: `openrouter/free` router + full live 400+ text model catalog & free filter)
- Google Gemini Direct (live model list via x-goog-api-key header + any custom model ID)
- OpenAI Direct (live model list + any custom model ID)
- Custom OpenAI-compatible endpoints (Groq, DeepSeek, Mistral, Cerebras, Together, Ollama, etc.)

Enforces:
- Grounded deterministic chart context (zero hallucinated math)
- 7-part structured beginner-friendly response format
- Secret-safe handling (never logs or echoes raw API keys; never places keys in URL query strings)
- SSRF guard on custom base URLs (blocks cloud-metadata / private LAN IPs)
"""

from __future__ import annotations

import ipaddress
import os
import re
import threading
import time
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import httpx

from .interpretations import build_grounded_ai_prompt, verify_ai_response_placements
from .security import mask_api_key

OPENROUTER_BASE = "https://openrouter.ai/api/v1"
OPENROUTER_REFERER = os.getenv("OPENROUTER_SITE_URL", "https://jyotishveda-production-5a6e58fc.up.railway.app")
OPENROUTER_TITLE = "JyotishVeda"

# Minimal offline-only fallback pointers (live catalog is fetched dynamically from each provider!)
FALLBACK_OPENROUTER_MODELS: List[Dict[str, Any]] = [
    {"id": "openrouter/free", "label": "OpenRouter Free Models Router (Auto-picks best free model)", "tier": "free", "is_free": True, "pricing_label": "Free"},
    {"id": "openrouter/auto", "label": "OpenRouter Auto Router (Dynamic selection)", "tier": "recommended", "is_free": False, "pricing_label": "Dynamic"},
]

DEFAULT_MODEL_BY_PROVIDER = {
    "openrouter": "openrouter/free",
    "gemini": "gemini-2.5-flash",
    "openai": "gpt-4.1-mini",
    "custom": "",
}

VALID_PROVIDERS = ("openrouter", "gemini", "openai", "custom")

_or_cache: tuple[float, List[Dict[str, Any]]] | None = None
_models_lock = threading.Lock()


def _is_free_price(val: Any) -> bool:
    if val is None:
        return False
    try:
        return float(val) == 0.0
    except (ValueError, TypeError):
        return False


def _is_text_model(row: Dict[str, Any]) -> bool:
    """Filter out image/audio-only models (e.g. Lyria) even when they also list text modality."""
    mid = str(row.get("id") or "").lower()
    if any(tok in mid for tok in ("lyria", "whisper", "tts", "dall-e", "flux", "stable-diffusion", "embedding")):
        return False
    arch = row.get("architecture") or {}
    out_mods = arch.get("output_modalities")
    if isinstance(out_mods, list) and out_mods:
        mods = {str(m).lower() for m in out_mods}
        if "text" not in mods or ("audio" in mods and mid.endswith("-preview")):
            return False
    return True


def _validate_custom_base_url(base_url: str) -> str:
    """Validate OpenAI-compatible custom base URL and guard against SSRF targets."""
    raw = (base_url or "").strip().rstrip("/")
    if not raw:
        raise ValueError("Custom provider requires a Base URL (e.g., https://api.groq.com/openai/v1).")
    parsed = urlparse(raw)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Base URL must start with http:// or https:// and include a valid hostname.")

    host = parsed.hostname.lower()
    # Allow explicit local model servers (Ollama/LM Studio) only in non-metadata loopback; block cloud metadata & private RFC1918
    if host in ("metadata.google.internal", "169.254.169.254"):
        raise ValueError("Blocked metadata host in custom Base URL.")
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_link_local or ip.is_multicast or ip.is_reserved:
            raise ValueError("Blocked reserved or link-local IP in custom Base URL.")
        if ip.is_private and not ip.is_loopback:
            raise ValueError("Private network IPs are blocked in custom Base URL.")
    except ValueError as exc:
        if "Blocked" in str(exc) or "Private" in str(exc):
            raise
        # hostname is a domain name, not a literal IP — allowed

    # Normalize trailing /chat/completions if user accidentally pasted the full endpoint
    if raw.endswith("/chat/completions"):
        raw = raw[: -len("/chat/completions")].rstrip("/")
    return raw


def _format_pricing_label(pricing: Dict[str, Any], is_free: bool) -> str:
    if is_free:
        return "Free"
    try:
        p = float(pricing.get("prompt", 0)) * 1_000_000
        c = float(pricing.get("completion", 0)) * 1_000_000
        if p <= 0 and c <= 0:
            return "Dynamic"
        return f"${p:.2f}/${c:.2f} / 1M"
    except Exception:
        return "Paid"


def _fetch_openrouter_models(refresh: bool = False) -> tuple[List[Dict[str, Any]], str]:
    global _or_cache
    now = time.monotonic()
    with _models_lock:
        if not refresh and _or_cache and (now - _or_cache[0]) < 3600:
            return _or_cache[1], "openrouter_cached"

    try:
        with httpx.Client(
            timeout=8.0,
            headers={"HTTP-Referer": OPENROUTER_REFERER, "X-Title": OPENROUTER_TITLE},
        ) as client:
            r = client.get(f"{OPENROUTER_BASE}/models")
            r.raise_for_status()
            rows = r.json().get("data") or []
    except Exception:
        return FALLBACK_OPENROUTER_MODELS, "fallback_offline"

    free_items: List[Dict[str, Any]] = []
    paid_items: List[Dict[str, Any]] = []
    seen = set()

    # Always pin openrouter/free router first if available
    router_row = next((x for x in rows if x.get("id") == "openrouter/free"), None)
    if router_row:
        seen.add("openrouter/free")
        free_items.append({
            "id": "openrouter/free",
            "label": "OpenRouter Free Models Router (Auto-picks best live free model)",
            "tier": "free",
            "is_free": True,
            "context_length": router_row.get("context_length"),
            "pricing_label": "Free",
        })

    for row in rows:
        mid = str(row.get("id") or "").strip()
        if not mid or mid in seen or not _is_text_model(row):
            continue
        seen.add(mid)
        pricing = row.get("pricing") or {}
        is_free = mid.endswith(":free") or (
            _is_free_price(pricing.get("prompt")) and _is_free_price(pricing.get("completion"))
        )
        entry: Dict[str, Any] = {
            "id": mid,
            "label": str(row.get("name") or mid),
            "tier": "free" if is_free else ("router" if mid.startswith("openrouter/") else "catalog"),
            "is_free": is_free,
            "context_length": row.get("context_length"),
            "pricing_label": _format_pricing_label(pricing, is_free),
        }
        if is_free:
            free_items.append(entry)
        else:
            paid_items.append(entry)

    # Sort free cleanly (avoid ~floating aliases burying concrete versions, though keep all of them accessible)
    free_items[1:] = sorted(free_items[1:], key=lambda x: (x["id"].startswith("~"), x["label"].lower()))
    paid_items.sort(key=lambda x: (not x["id"].startswith("openrouter/"), x["label"].lower()))

    combined = free_items + paid_items
    if not combined:
        combined = FALLBACK_OPENROUTER_MODELS
        return combined, "fallback_empty"

    with _models_lock:
        _or_cache = (now, combined)
    return combined, "openrouter_live"


def _fetch_gemini_models_live(api_key: str) -> tuple[List[Dict[str, Any]], str]:
    try:
        with httpx.Client(timeout=8.0, headers={"x-goog-api-key": api_key}) as client:
            r = client.get("https://generativelanguage.googleapis.com/v1beta/models")
            r.raise_for_status()
            rows = r.json().get("models") or []
    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code if exc.response is not None else 0
        return [], f"Could not fetch Gemini models (HTTP {code}). Check your API key or try OpenRouter (free)."
    except Exception:
        return [], "Could not reach Gemini models endpoint."

    items: List[Dict[str, Any]] = []
    for row in rows:
        methods = row.get("supportedGenerationMethods") or []
        if "generateContent" not in methods:
            continue
        raw_name = str(row.get("name") or "")
        mid = raw_name.replace("models/", "").strip()
        if not mid or any(bad in mid for bad in ("embedding", "imagen", "veo", "aqa", "tts")):
            continue
        items.append({
            "id": mid,
            "label": str(row.get("displayName") or mid),
            "tier": "recommended" if "flash" in mid else "catalog",
            "is_free": False,
            "context_length": row.get("inputTokenLimit"),
            "pricing_label": "Account quota",
        })
    # Sort newest/flash models first
    items.sort(key=lambda x: (not ("flash" in x["id"] and "preview" not in x["id"]), x["id"]), reverse=False)
    # Flip version preference so higher version numbers float up
    items.sort(key=lambda x: x["id"], reverse=True)
    return items, "gemini_live"


def _fetch_openai_compatible_models_live(base_url: str, api_key: str, source_tag: str) -> tuple[List[Dict[str, Any]], str]:
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    try:
        with httpx.Client(timeout=8.0, headers=headers) as client:
            r = client.get(f"{base_url.rstrip('/')}/models")
            r.raise_for_status()
            rows = r.json().get("data") or []
    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code if exc.response is not None else 0
        return [], f"Could not fetch models from endpoint (HTTP {code}). You can still type any model ID manually."
    except Exception:
        return [], "Could not reach models endpoint. You can still type any model ID manually."

    items: List[Dict[str, Any]] = []
    for row in rows:
        mid = str(row.get("id") or "").strip()
        if not mid or any(bad in mid.lower() for bad in ("whisper", "tts", "dall-e", "embedding", "moderation", "audio")):
            continue
        items.append({
            "id": mid,
            "label": str(row.get("name") or mid),
            "tier": "catalog",
            "is_free": False,
            "pricing_label": "Provider",
        })
    items.sort(key=lambda x: x["id"].lower())
    return items, source_tag


def list_provider_models(
    provider: str = "openrouter",
    refresh: bool = False,
    free_only: bool = False,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
) -> Dict[str, Any]:
    """Return live models dynamically for any supported provider (never logs/exposes keys)."""
    if provider == "openrouter":
        all_models, source = _fetch_openrouter_models(refresh=refresh)
        free_count = sum(1 for m in all_models if m.get("is_free"))
        models = [m for m in all_models if m.get("is_free")] if free_only else all_models
        default_id = "openrouter/free" if any(m["id"] == "openrouter/free" for m in models) else (models[0]["id"] if models else "openrouter/free")
        return {
            "provider": "openrouter",
            "default_model": default_id,
            "models": models,
            "total_count": len(all_models),
            "free_count": free_count,
            "source": source,
            "hint": "Pick any model from the live OpenRouter catalog or type any custom model ID (e.g. openrouter/free).",
        }

    if provider == "gemini":
        resolved, _ = resolve_api_key("gemini", api_key)
        if resolved:
            models, source_or_err = _fetch_gemini_models_live(resolved)
            if models:
                return {
                    "provider": "gemini",
                    "default_model": models[0]["id"],
                    "models": models,
                    "total_count": len(models),
                    "free_count": 0,
                    "source": source_or_err,
                    "hint": "Fetched live models enabled for your Gemini API key.",
                }
            return {
                "provider": "gemini",
                "default_model": DEFAULT_MODEL_BY_PROVIDER["gemini"],
                "models": [],
                "total_count": 0,
                "free_count": 0,
                "source": "gemini_error",
                "warning": source_or_err,
            }
        return {
            "provider": "gemini",
            "default_model": DEFAULT_MODEL_BY_PROVIDER["gemini"],
            "models": [
                {"id": "gemini-2.5-flash", "label": "Gemini 2.5 Flash (enter key & refresh for live list)", "tier": "recommended", "is_free": False},
                {"id": "gemini-2.5-pro", "label": "Gemini 2.5 Pro", "tier": "catalog", "is_free": False},
            ],
            "total_count": 2,
            "free_count": 0,
            "source": "hint",
            "hint": "Paste your Gemini API key and click Refresh to load the exact models active on your account, or type any model ID.",
        }

    if provider == "openai":
        resolved, _ = resolve_api_key("openai", api_key)
        if resolved:
            models, source_or_err = _fetch_openai_compatible_models_live("https://api.openai.com/v1", resolved, "openai_live")
            if models:
                return {
                    "provider": "openai",
                    "default_model": next((m["id"] for m in models if "mini" in m["id"]), models[0]["id"]),
                    "models": models,
                    "total_count": len(models),
                    "free_count": 0,
                    "source": source_or_err,
                    "hint": "Fetched live OpenAI models enabled for your API key.",
                }
            return {
                "provider": "openai",
                "default_model": DEFAULT_MODEL_BY_PROVIDER["openai"],
                "models": [],
                "total_count": 0,
                "free_count": 0,
                "source": "openai_error",
                "warning": source_or_err,
            }
        return {
            "provider": "openai",
            "default_model": DEFAULT_MODEL_BY_PROVIDER["openai"],
            "models": [
                {"id": "gpt-4.1-mini", "label": "GPT-4.1 Mini (enter key & refresh for live list)", "tier": "recommended", "is_free": False},
                {"id": "gpt-4.1", "label": "GPT-4.1", "tier": "catalog", "is_free": False},
            ],
            "total_count": 2,
            "free_count": 0,
            "source": "hint",
            "hint": "Paste your OpenAI API key and click Refresh to load your live model catalog, or type any model ID.",
        }

    # Custom OpenAI-compatible endpoint
    if base_url:
        try:
            clean = _validate_custom_base_url(base_url)
            resolved, _ = resolve_api_key("custom", api_key)
            models, source_or_err = _fetch_openai_compatible_models_live(clean, resolved, "custom_live")
            if models:
                return {
                    "provider": "custom",
                    "default_model": models[0]["id"],
                    "models": models,
                    "total_count": len(models),
                    "free_count": 0,
                    "source": source_or_err,
                }
            return {
                "provider": "custom",
                "default_model": "",
                "models": [],
                "total_count": 0,
                "free_count": 0,
                "source": "custom_error",
                "warning": source_or_err,
            }
        except ValueError as exc:
            return {"provider": "custom", "default_model": "", "models": [], "total_count": 0, "free_count": 0, "source": "invalid_url", "warning": str(exc)}

    return {
        "provider": "custom",
        "default_model": "",
        "models": [],
        "total_count": 0,
        "free_count": 0,
        "source": "custom_hint",
        "hint": "Enter any OpenAI-compatible Base URL (Groq, DeepSeek, Mistral, Cerebras, Together, Ollama, etc.) and any model ID.",
    }


def resolve_api_key(provider: str, user_key: Optional[str] = None) -> tuple[str, str]:
    """Return (api_key, source) where source is 'user' | 'server_env' | 'none'."""
    uk = (user_key or "").strip()
    if uk:
        return uk, "user"
    env_var = {
        "openrouter": "OPENROUTER_API_KEY",
        "gemini": "GEMINI_API_KEY",
        "openai": "OPENAI_API_KEY",
        "custom": "CUSTOM_AI_API_KEY",
    }.get(provider, "OPENROUTER_API_KEY")
    ek = os.getenv(env_var, "").strip()
    if ek:
        return ek, "server_env"
    return "", "none"


def build_structured_prompt(chart: Dict[str, Any], question: str, reading_depth: str = "balanced", history: Optional[List[Dict[str, str]]] = None) -> str:
    """Wrap verified chart context with mandatory 7-section plain-English response template."""
    base = build_grounded_ai_prompt(chart, question)
    depth_note = {
        "plain": "Write in simple everyday English. Avoid unexplained Sanskrit jargon; translate every term clearly.",
        "balanced": "Use clear English alongside Sanskrit terms followed by brief plain-English meanings.",
        "scholar": "Include precise sidereal degrees, houses, Nakshatra Padas, Shadbala Rupas/ratios, divisional charts, and classical source references.",
    }.get(reading_depth, "Use balanced, accessible Jyotisha explanations.")

    hist_txt = ""
    if history:
        recent = history[-6:]
        lines = []
        for msg in recent:
            role = "User" if msg.get("role") == "user" else "Assistant"
            content = str(msg.get("content", ""))[:400]
            if content:
                lines.append(f"{role}: {content}")
        if lines:
            hist_txt = "\nRECENT CONVERSATION:\n" + "\n".join(lines) + "\n"

    structure = (
        f"\nREADING DEPTH: {depth_note}\n"
        "Respond using EXACTLY these 7 concise markdown headings:\n"
        "### 1. Simple Explanation\n"
        "### 2. What the Chart Indicates\n"
        "### 3. Astrological Reasoning\n"
        "### 4. Relevant Planetary Positions\n"
        "### 5. Traditional Interpretation\n"
        "### 6. Important Limitations\n"
        "### 7. Practical Takeaway\n"
        "Rules: Copy degrees, signs, houses, Shadbala, SAV, and Dasha names verbatim from the JSON. "
        "Do NOT invent placements, do NOT predict death/illness/guaranteed financial returns, and distinguish "
        "traditional Jyotish symbolism from scientific evidence.\n"
    )
    return base + hist_txt + structure


def build_offline_structured_answer(chart: Dict[str, Any], question: str, reading_depth: str = "balanced") -> str:
    """Deterministic 7-section grounded fallback when no API key is configured."""
    asc = (chart.get("houses") or {}).get("ascendant")
    moon = chart["planets"]["Moon"]
    sb = (chart.get("shadbala") or {}).get("shadbala") or {}
    va = ((chart.get("dashas") or {}).get("vimshottari") or {}).get("active") or {}
    yogas = (chart.get("yogas") or {}).get("yogas") or []
    av = chart.get("ashtakavarga") or {}

    if not chart["meta"]["birth_time_known"] or not asc:
        return (
            "### 1. Simple Explanation\n"
            f"Your birth time is marked unknown, so we rely on your Moon sign ({moon['sign']}) without guessing a Rising sign.\n\n"
            "### 2. What the Chart Indicates\n"
            f"For your question (“{question[:160]}”), lunar temperament points to {moon['sign']} ({moon['nakshatra']} star).\n\n"
            "### 3. Astrological Reasoning\n"
            "Ascendant, houses, Shadbala, Ashtakavarga, and Dashas depend on exact birth time and are intentionally withheld for accuracy.\n\n"
            "### 4. Relevant Planetary Positions\n"
            f"- Moon: {moon['sign']} {moon['dms']} ({moon['nakshatra']} Pada {moon['pada']})\n"
            f"- Sun: {chart['planets']['Sun']['sign']} {chart['planets']['Sun']['dms']}\n\n"
            "### 5. Traditional Interpretation\n"
            "Classical texts fall back to Chandra Lagna (reading from the Moon) when birth time cannot be verified.\n\n"
            "### 6. Important Limitations\n"
            "Add your exact birth time and birthplace via autocomplete to unlock houses, Dashas, Shadbala, and divisional charts.\n\n"
            "### 7. Practical Takeaway\n"
            "Check family records or birth certificate for the birth time, then re-run this question for a complete house-level reading."
        )

    ranked = sorted(sb.items(), key=lambda kv: kv[1]["ratio"], reverse=True)
    top_p, top_sb = ranked[0]
    low_p, low_sb = ranked[-1]
    md, ad, pd = va.get("mahadasha", "—"), va.get("antardasha", "—"), va.get("pratyantardasha", "—")
    asc_txt = f"{asc['sign']} ({asc['dms']})" if reading_depth == "scholar" else f"{asc['sign']} Rising"
    low_note = (
        f"above baseline ({low_sb['ratio']}× required), simply ranked lowest relative to your other planets"
        if low_sb["ratio"] >= 1.0
        else f"below baseline ({low_sb['ratio']}× required), suggesting steady pacing"
    )
    yoga_line = ", ".join(y["name"] for y in yogas[:4]) if yogas else "No major classical yogas listed"

    return (
        "### 1. Simple Explanation\n"
        f"This offline summary uses your verified birth chart directly ({asc_txt}, {moon['sign']} Moon) to give grounded context for “{question[:140]}”.\n\n"
        "### 2. What the Chart Indicates\n"
        f"Your strongest planetary indicator by Shadbala ratio is **{top_p}** ({top_sb['total_rupas']} Rupas, {top_sb['ratio']}× its baseline). "
        f"You are currently in the **{md}–{ad}–{pd}** Vimshottari period.\n\n"
        "### 3. Astrological Reasoning\n"
        f"Jyotisha combines natal dignity, six-fold strength (Shadbala), house support (Sarvashtakavarga = {av.get('sav_total', '—')}), and active timing ({md} major / {ad} sub / {pd} micro period).\n\n"
        "### 4. Relevant Planetary Positions\n"
        f"- Ascendant (Lagna): {asc['sign']} {asc['dms']} · {asc['nakshatra']} P{asc['pada']}\n"
        f"- Moon: {moon['sign']} {moon['dms']} · {moon['nakshatra']} P{moon['pada']}\n"
        f"- Top Shadbala: {top_p} {top_sb['total_rupas']}R ({top_sb['ratio']}× req)\n"
        f"- Lowest Relative Shadbala: {low_p} {low_sb['total_rupas']}R ({low_note})\n\n"
        "### 5. Traditional Interpretation\n"
        f"Active classical patterns include: {yoga_line}. Traditional texts read these patterns as tendencies that mature during the corresponding planetary periods.\n\n"
        "### 6. Important Limitations\n"
        "No live AI API key is configured, so this is a deterministic offline synthesis rather than a free-form conversation. Astrology reflects traditional symbolism, not medical, legal, or financial advice.\n\n"
        "### 7. Practical Takeaway\n"
        f"Lean into {top_p}-aligned strengths during the current {md}–{ad} chapter (AD runs until {va.get('ad_end', '—')}). Add a free OpenRouter key in AI Settings (default model: `openrouter/free`) to ask tailored follow-up questions."
    )


def _extract_openai_text(data: Dict[str, Any]) -> str:
    choices = data.get("choices") or []
    if not choices or not isinstance(choices[0].get("message"), dict):
        raise ValueError("Malformed provider response: missing choices/message.")
    msg = choices[0]["message"]
    content = msg.get("content")
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    text = str(content or "").strip()
    # Strip optional <think>...</think> reasoning wrapper emitted by some open-weight models
    text = re.sub(r"<think>[\s\S]*?</think>", "", text).strip()
    return text


async def test_provider_connection(
    provider: str,
    api_key: str,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
) -> Dict[str, Any]:
    """Perform a minimal token probe to verify API key & any custom model connectivity safely."""
    resolved, source = resolve_api_key(provider, api_key)
    if provider != "custom" and not resolved:
        return {"ok": False, "provider": provider, "error": "No API key provided or configured on server.", "key_hint": ""}

    chosen = (model or "").strip() or DEFAULT_MODEL_BY_PROVIDER.get(provider, "openrouter/free")
    if not chosen:
        return {"ok": False, "provider": provider, "error": "Please enter a model ID to test.", "key_hint": mask_api_key(resolved)}

    clean_base = ""
    if provider == "custom":
        try:
            clean_base = _validate_custom_base_url(base_url or "")
        except ValueError as exc:
            return {"ok": False, "provider": provider, "error": str(exc), "key_hint": mask_api_key(resolved)}

    t0 = time.monotonic()
    hint = mask_api_key(resolved)

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            if provider == "openrouter":
                r = await client.post(
                    f"{OPENROUTER_BASE}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {resolved}",
                        "HTTP-Referer": OPENROUTER_REFERER,
                        "X-Title": OPENROUTER_TITLE,
                    },
                    json={"model": chosen, "messages": [{"role": "user", "content": "Reply with OK only."}], "max_tokens": 16},
                )
            elif provider == "openai":
                r = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {resolved}"},
                    json={"model": chosen, "messages": [{"role": "user", "content": "Reply with OK only."}], "max_tokens": 16},
                )
            elif provider == "custom":
                hdrs = {"Authorization": f"Bearer {resolved}"} if resolved else {}
                r = await client.post(
                    f"{clean_base}/chat/completions",
                    headers=hdrs,
                    json={"model": chosen, "messages": [{"role": "user", "content": "Reply with OK only."}], "max_tokens": 16},
                )
            else:
                r = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{chosen}:generateContent",
                    headers={"x-goog-api-key": resolved},
                    json={"contents": [{"parts": [{"text": "Reply with OK only."}]}], "generationConfig": {"maxOutputTokens": 16}},
                )

        latency_ms = round((time.monotonic() - t0) * 1000)
        if r.status_code in (401, 403):
            return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Authentication failed — check that your API key is valid and matches this provider.", "latency_ms": latency_ms}
        if r.status_code == 404:
            extra = " Click Refresh to load live models enabled for your account." if provider in ("gemini", "openai", "openrouter") else ""
            return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": f"Model '{chosen}' was not found or is unavailable on this provider.{extra}", "latency_ms": latency_ms}
        if r.status_code == 429:
            return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Rate limit or credit limit reached on this API key / model.", "latency_ms": latency_ms}
        r.raise_for_status()
        payload = r.json()
        if not isinstance(payload, dict):
            return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Malformed response received from provider.", "latency_ms": latency_ms}
        served_model = str(payload.get("model") or chosen)
        return {"ok": True, "provider": provider, "model": served_model, "key_hint": hint, "source": source, "latency_ms": latency_ms, "message": f"Connected to {served_model} successfully."}
    except httpx.TimeoutException:
        return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Connection timed out after 20 seconds."}
    except httpx.HTTPError as exc:
        return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": f"Provider request failed ({exc.__class__.__name__})."}
    except Exception:
        return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Unexpected error while testing provider connection."}


async def run_grounded_ai(
    chart: Dict[str, Any],
    question: str,
    provider: str = "openrouter",
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    reading_depth: str = "balanced",
    history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Run grounded AI call across OpenRouter, Gemini, OpenAI, or any custom OpenAI-compatible API."""
    resolved, source = resolve_api_key(provider, api_key)
    prompt = build_structured_prompt(chart, question, reading_depth=reading_depth, history=history)

    if provider != "custom" and not resolved:
        return {
            "mode": "offline_grounded_fallback",
            "provider": provider,
            "model": "deterministic-engine",
            "answer": build_offline_structured_answer(chart, question, reading_depth=reading_depth),
            "verification": {"verified_mentions": [], "potential_mismatches": [], "clean": True},
            "usage": None,
        }

    chosen = (model or "").strip() or DEFAULT_MODEL_BY_PROVIDER.get(provider, "openrouter/free")
    if not chosen:
        raise ValueError("Please enter a model ID before asking.")

    clean_base = _validate_custom_base_url(base_url or "") if provider == "custom" else ""
    usage = None
    served_model = chosen

    async with httpx.AsyncClient(timeout=60.0) as client:
        if provider == "openrouter":
            r = await client.post(
                f"{OPENROUTER_BASE}/chat/completions",
                headers={
                    "Authorization": f"Bearer {resolved}",
                    "HTTP-Referer": OPENROUTER_REFERER,
                    "X-Title": OPENROUTER_TITLE,
                },
                json={
                    "model": chosen,
                    "messages": [
                        {"role": "system", "content": "You are JyotishVeda, a calm, grounded, ethical Vedic astrology assistant. Never invent planetary positions."},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.25,
                },
            )
            r.raise_for_status()
            data = r.json()
            served_model = str(data.get("model") or chosen)
            answer = _extract_openai_text(data)
            usage = data.get("usage")
        elif provider == "openai":
            r = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {resolved}"},
                json={"model": chosen, "messages": [{"role": "user", "content": prompt}], "temperature": 0.25},
            )
            r.raise_for_status()
            data = r.json()
            served_model = str(data.get("model") or chosen)
            answer = _extract_openai_text(data)
            usage = data.get("usage")
        elif provider == "custom":
            hdrs = {"Authorization": f"Bearer {resolved}"} if resolved else {}
            r = await client.post(
                f"{clean_base}/chat/completions",
                headers=hdrs,
                json={
                    "model": chosen,
                    "messages": [
                        {"role": "system", "content": "You are JyotishVeda, a calm, grounded, ethical Vedic astrology assistant. Never invent planetary positions."},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.25,
                },
            )
            r.raise_for_status()
            data = r.json()
            served_model = str(data.get("model") or chosen)
            answer = _extract_openai_text(data)
            usage = data.get("usage")
        else:
            r = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{chosen}:generateContent",
                headers={"x-goog-api-key": resolved},
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            r.raise_for_status()
            data = r.json()
            cands = data.get("candidates") or []
            parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
            if not parts or "text" not in parts[0]:
                raise ValueError("Malformed Gemini response: missing candidate text.")
            answer = str(parts[0]["text"]).strip()
            usage = data.get("usageMetadata")

    if not answer:
        raise ValueError("AI provider returned an empty response. Try another model or retry.")

    verification = verify_ai_response_placements(answer, chart)
    return {
        "mode": f"ai_grounded_{provider}",
        "provider": provider,
        "model": served_model,
        "key_source": source,
        "answer": answer,
        "verification": verification,
        "usage": usage,
    }
