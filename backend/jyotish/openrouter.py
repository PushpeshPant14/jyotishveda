"""Multi-Provider Grounded AI & OpenRouter Integration.

Supports OpenRouter (official OpenAI-compatible API), Google Gemini, and OpenAI.
Enforces:
- Grounded deterministic chart context (zero hallucinated math)
- 7-part structured beginner-friendly response format
- Secret-safe handling (never logs or echoes raw API keys)
- Cached OpenRouter model directory with curated defaults
"""

from __future__ import annotations

import os
import threading
import time
from typing import Any, Dict, List, Optional

import httpx

from .interpretations import build_grounded_ai_prompt, verify_ai_response_placements
from .security import mask_api_key

OPENROUTER_BASE = "https://openrouter.ai/api/v1"
OPENROUTER_REFERER = os.getenv("OPENROUTER_SITE_URL", "https://jyotishveda-production-5a6e58fc.up.railway.app")
OPENROUTER_TITLE = "JyotishVeda"

CURATED_OPENROUTER_MODELS: List[Dict[str, str]] = [
    {"id": "google/gemini-2.0-flash-001", "label": "Gemini 2.0 Flash (Fast & Grounded)", "tier": "recommended"},
    {"id": "anthropic/claude-3.5-sonnet", "label": "Claude 3.5 Sonnet (Clear Explanations)", "tier": "quality"},
    {"id": "openai/gpt-4o-mini", "label": "GPT-4o Mini (Balanced & Affordable)", "tier": "fast"},
    {"id": "openai/gpt-4o", "label": "GPT-4o (Deep Analysis)", "tier": "quality"},
    {"id": "meta-llama/llama-3.3-70b-instruct:free", "label": "Llama 3.3 70B Instruct (Free Tier)", "tier": "free"},
    {"id": "deepseek/deepseek-chat", "label": "DeepSeek Chat (Reasoning)", "tier": "fast"},
]

CURATED_GEMINI_MODELS = [
    {"id": "gemini-2.0-flash", "label": "Gemini 2.0 Flash", "tier": "recommended"},
    {"id": "gemini-1.5-pro", "label": "Gemini 1.5 Pro", "tier": "quality"},
]

CURATED_OPENAI_MODELS = [
    {"id": "gpt-4o-mini", "label": "GPT-4o Mini", "tier": "recommended"},
    {"id": "gpt-4o", "label": "GPT-4o", "tier": "quality"},
]

_models_cache: tuple[float, List[Dict[str, str]]] | None = None
_models_lock = threading.Lock()


def list_provider_models(provider: str = "openrouter", refresh: bool = False) -> Dict[str, Any]:
    """Return curated + cached live OpenRouter models without exposing keys."""
    if provider == "gemini":
        return {"provider": "gemini", "default_model": "gemini-2.0-flash", "models": CURATED_GEMINI_MODELS, "source": "curated"}
    if provider == "openai":
        return {"provider": "openai", "default_model": "gpt-4o-mini", "models": CURATED_OPENAI_MODELS, "source": "curated"}

    global _models_cache
    now = time.monotonic()
    with _models_lock:
        if not refresh and _models_cache and (now - _models_cache[0]) < 3600:
            return {
                "provider": "openrouter",
                "default_model": CURATED_OPENROUTER_MODELS[0]["id"],
                "models": _models_cache[1],
                "source": "openrouter_cached",
            }

    fetched: List[Dict[str, str]] = []
    try:
        with httpx.Client(timeout=5.0, headers={"HTTP-Referer": OPENROUTER_REFERER, "X-Title": OPENROUTER_TITLE}) as client:
            r = client.get(f"{OPENROUTER_BASE}/models")
            r.raise_for_status()
            rows = r.json().get("data") or []
            seen = {m["id"] for m in CURATED_OPENROUTER_MODELS}
            for row in rows:
                mid = row.get("id")
                if not mid or mid in seen:
                    continue
                if any(mid.startswith(p) for p in ("openai/", "anthropic/", "google/", "meta-llama/", "deepseek/", "mistralai/", "qwen/")):
                    fetched.append({
                        "id": mid,
                        "label": row.get("name") or mid,
                        "tier": "free" if mid.endswith(":free") else "catalog",
                    })
                    seen.add(mid)
                if len(fetched) >= 40:
                    break
    except Exception:
        fetched = []

    combined = CURATED_OPENROUTER_MODELS + fetched
    with _models_lock:
        _models_cache = (now, combined)
    return {
        "provider": "openrouter",
        "default_model": CURATED_OPENROUTER_MODELS[0]["id"],
        "models": combined,
        "source": "openrouter_live" if fetched else "curated",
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
        f"Lean into {top_p}-aligned strengths during the current {md}–{ad} chapter (AD runs until {va.get('ad_end', '—')}). Add an OpenRouter key in AI Settings to ask tailored follow-up questions."
    )


async def test_provider_connection(provider: str, api_key: str, model: Optional[str] = None) -> Dict[str, Any]:
    """Perform a minimal token probe to verify API key & model connectivity safely."""
    resolved, source = resolve_api_key(provider, api_key)
    if not resolved:
        return {"ok": False, "provider": provider, "error": "No API key provided or configured on server.", "key_hint": ""}

    t0 = time.monotonic()
    hint = mask_api_key(resolved)
    chosen = model or (
        CURATED_OPENROUTER_MODELS[0]["id"] if provider == "openrouter"
        else "gpt-4o-mini" if provider == "openai"
        else "gemini-2.0-flash"
    )

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            if provider == "openrouter":
                r = await client.post(
                    f"{OPENROUTER_BASE}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {resolved}",
                        "HTTP-Referer": OPENROUTER_REFERER,
                        "X-Title": OPENROUTER_TITLE,
                    },
                    json={"model": chosen, "messages": [{"role": "user", "content": "Reply with OK only."}], "max_tokens": 8},
                )
            elif provider == "openai":
                r = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {resolved}"},
                    json={"model": chosen, "messages": [{"role": "user", "content": "Reply with OK only."}], "max_tokens": 8},
                )
            else:
                r = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{chosen}:generateContent",
                    params={"key": resolved},
                    json={"contents": [{"parts": [{"text": "Reply with OK only."}]}], "generationConfig": {"maxOutputTokens": 8}},
                )

        latency_ms = round((time.monotonic() - t0) * 1000)
        if r.status_code == 401 or r.status_code == 403:
            return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Authentication failed — check that your API key is valid and active.", "latency_ms": latency_ms}
        if r.status_code == 404:
            return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": f"Model '{chosen}' was not found or is unavailable on this provider.", "latency_ms": latency_ms}
        if r.status_code == 429:
            return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Rate limit or credit limit reached on this API key.", "latency_ms": latency_ms}
        r.raise_for_status()
        payload = r.json()
        if not isinstance(payload, dict):
            return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Malformed response received from provider.", "latency_ms": latency_ms}
        return {"ok": True, "provider": provider, "model": chosen, "key_hint": hint, "source": source, "latency_ms": latency_ms, "message": "Connection verified successfully."}
    except httpx.TimeoutException:
        return {"ok": False, "provider": provider, "model": chosen, "key_hint": hint, "error": "Connection timed out after 15 seconds."}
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
    reading_depth: str = "balanced",
    history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Run grounded AI call (OpenRouter / Gemini / OpenAI) with deterministic offline fallback."""
    resolved, source = resolve_api_key(provider, api_key)
    prompt = build_structured_prompt(chart, question, reading_depth=reading_depth, history=history)

    if not resolved:
        return {
            "mode": "offline_grounded_fallback",
            "provider": provider,
            "model": "deterministic-engine",
            "answer": build_offline_structured_answer(chart, question, reading_depth=reading_depth),
            "verification": {"verified_mentions": [], "potential_mismatches": [], "clean": True},
            "usage": None,
        }

    chosen = model or (
        CURATED_OPENROUTER_MODELS[0]["id"] if provider == "openrouter"
        else "gpt-4o-mini" if provider == "openai"
        else "gemini-2.0-flash"
    )
    usage = None

    async with httpx.AsyncClient(timeout=45.0) as client:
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
            choices = data.get("choices") or []
            if not choices or not isinstance(choices[0].get("message"), dict):
                raise ValueError("Malformed OpenRouter response: missing choices/message.")
            answer = str(choices[0]["message"].get("content") or "").strip()
            usage = data.get("usage")
        elif provider == "openai":
            r = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {resolved}"},
                json={"model": chosen, "messages": [{"role": "user", "content": prompt}], "temperature": 0.25},
            )
            r.raise_for_status()
            data = r.json()
            choices = data.get("choices") or []
            if not choices or not isinstance(choices[0].get("message"), dict):
                raise ValueError("Malformed OpenAI response: missing choices/message.")
            answer = str(choices[0]["message"].get("content") or "").strip()
            usage = data.get("usage")
        else:
            r = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{chosen}:generateContent",
                params={"key": resolved},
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
        raise ValueError("AI provider returned an empty response.")

    verification = verify_ai_response_placements(answer, chart)
    return {
        "mode": f"ai_grounded_{provider}",
        "provider": provider,
        "model": chosen,
        "key_source": source,
        "answer": answer,
        "verification": verification,
        "usage": usage,
    }
