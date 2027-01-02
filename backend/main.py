"""FastAPI backend for JyotishVeda — Ancient Vedic Astrology Suite."""

from __future__ import annotations

import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from jyotish.cities import search_cities
from jyotish.constants import AYANAMSA_OPTIONS, HOUSE_SYSTEM_OPTIONS, HOUSE_SIGNIFICATIONS, SIGN_NAMES
from jyotish.daily_weather import compute_daily_weather
from jyotish.engine import compute_full_chart
from jyotish.ephemeris import calc_all_planets, calc_compact_positions, calc_houses, calc_sunrise_sunset, local_to_utc, make_context, resolve_timezone, utc_to_jd
from jyotish.geocoding import search_locations
from jyotish.matching import compute_compatibility
from jyotish.nadi_tajika_lalkitab import compute_varshaphala
from jyotish.openrouter import VALID_PROVIDERS, list_provider_models, run_grounded_ai, test_provider_connection
from jyotish.panchanga import compute_panchanga
from jyotish.pdf_report import MODULE_TITLES, export_csv_bytes, export_json_bytes, generate_pdf_report
from jyotish.playbook import build_playbook
from jyotish.security import rate_limiter
from jyotish.synastry_qa import GUIDED_QUESTIONS, answer_guided_question, compute_synastry
from jyotish.transits_muhurta import compute_prashna, compute_transits, scan_muhurta
from jyotish.vargas import _varga_sign

app = FastAPI(
    title="JyotishVeda API",
    description="Reliable Swiss Ephemeris 3 (DE441) Multi-Tradition Ancient Vedic Astrology Engine",
    version="2.0.0",
)

_raw_origins = os.getenv("ALLOWED_ORIGINS", "*").strip()
_allowed_origins = ["*"] if _raw_origins == "*" else [o.strip() for o in _raw_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=_allowed_origins != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
    return response


def _check_rate(request: Request, bucket: str, limit: int, window_seconds: int = 60) -> None:
    ip = request.client.host if request.client else "unknown"
    allowed, retry = rate_limiter.allow(f"{bucket}:{ip}", limit, window_seconds)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=f"Too many requests for {bucket}. Please wait {retry}s and try again.",
            headers={"Retry-After": str(retry)},
        )


def _safe_filename(raw: str, ext: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", (raw or "jyotishveda").strip()).strip("_")[:60]
    return f"{cleaned or 'jyotishveda'}.{ext}"


class BirthInput(BaseModel):
    name: str = Field(default="Native", max_length=100)
    year: int = Field(ge=1200, le=2400)
    month: int = Field(ge=1, le=12)
    day: int = Field(ge=1, le=31)
    hour: int = Field(default=12, ge=0, le=23)
    minute: int = Field(default=0, ge=0, le=59)
    second: int = Field(default=0, ge=0, le=59)
    lat: float = Field(ge=-89.9, le=89.9)
    lon: float = Field(ge=-180.0, le=180.0)
    tz_name: Optional[str] = None
    location_label: str = ""
    birth_time_known: bool = True
    ayanamsa: str = "lahiri"
    node_mode: str = "mean"
    house_system: str = "whole_sign"
    hora_mode: str = "parashari"
    dasha_year_days: float = 365.2425
    include_node_aspects: bool = True
    dst_fold: int = 0
    ref_date_iso: Optional[str] = None
    elevation_m: Optional[float] = None
    gender: str = Field(default="unspecified")  # unspecified | male | female


class MatchRequest(BaseModel):
    partner_a: BirthInput
    partner_b: BirthInput
    mode: str = "romance"  # romance | business | friendship
    bride_is: Optional[str] = None  # "a" | "b" | "auto" | None (auto-derives from genders when clear)
    reading_depth: str = "balanced"  # plain | balanced | scholar


class DailyWeatherRequest(BaseModel):
    birth: BirthInput
    date_iso: Optional[str] = None


class GuidedQARequest(BaseModel):
    birth: BirthInput
    question_id: str


class EventContextRequest(BaseModel):
    birth: BirthInput
    event_date_iso: str


class VarshaphalaRequest(BaseModel):
    birth: BirthInput
    target_year: int = Field(ge=1200, le=2400)


class TransitsRequest(BaseModel):
    birth: BirthInput
    transit_date_iso: Optional[str] = None  # YYYY-MM-DD or full ISO


class PrashnaRequest(BaseModel):
    lat: float = Field(ge=-89.9, le=89.9)
    lon: float = Field(ge=-180.0, le=180.0)
    tz_name: Optional[str] = None
    query_house: int = Field(default=7, ge=1, le=12)
    question: str = Field(default="", max_length=400)
    ayanamsa: str = "lahiri"
    node_mode: str = "mean"


class MuhurtaRequest(BaseModel):
    start_date_iso: str
    days: int = Field(default=7, ge=1, le=14)
    lat: float = Field(ge=-89.9, le=89.9)
    lon: float = Field(ge=-180.0, le=180.0)
    tz_name: Optional[str] = None
    birth: Optional[BirthInput] = None
    ayanamsa: str = "lahiri"


class PanchangaRequest(BaseModel):
    year: int = Field(ge=1200, le=2400)
    month: int = Field(ge=1, le=12)
    day: int = Field(ge=1, le=31)
    hour: int = Field(default=6, ge=0, le=23)
    minute: int = Field(default=0, ge=0, le=59)
    lat: float = Field(ge=-89.9, le=89.9)
    lon: float = Field(ge=-180.0, le=180.0)
    tz_name: Optional[str] = None
    ayanamsa: str = "lahiri"


class AIInterpretRequest(BaseModel):
    birth: BirthInput
    question: str = Field(min_length=2, max_length=1200)
    provider: str = Field(default="openrouter")  # "openrouter" | "gemini" | "openai" | "custom"
    api_key: Optional[str] = None
    model: Optional[str] = None
    base_url: Optional[str] = None
    reading_depth: str = Field(default="balanced")
    history: Optional[List[Dict[str, str]]] = None


class AITestRequest(BaseModel):
    provider: str = Field(default="openrouter")
    api_key: str = Field(default="")
    model: Optional[str] = None
    base_url: Optional[str] = None


class AIModelsRequest(BaseModel):
    provider: str = Field(default="openrouter")
    refresh: bool = False
    free_only: bool = False
    api_key: Optional[str] = None
    base_url: Optional[str] = None


class ExportPdfRequest(BaseModel):
    birth: BirthInput
    module: str = Field(default="complete")
    depth: str = Field(default="balanced")
    lang: str = Field(default="en")
    chart_style: str = Field(default="north")
    include_charts: bool = True
    include_tables: bool = True
    include_technical: bool = True
    include_explanations: bool = True
    include_ai: bool = True
    include_glossary: bool = True
    include_references: bool = True
    partner_b: Optional[BirthInput] = None
    synastry_mode: str = Field(default="romance")
    bride_is: Optional[str] = Field(default=None)
    target_year: Optional[int] = Field(default=None, ge=1200, le=2400)
    date_iso: Optional[str] = None
    ai_history: Optional[List[Dict[str, Any]]] = None


class ExportCsvRequest(BaseModel):
    birth: BirthInput
    dataset: str = Field(default="planets")  # planets | shadbala | ashtakavarga | dashas | yogas


class ExportJsonRequest(BaseModel):
    birth: BirthInput
    extras: Optional[Dict[str, Any]] = None


def _run_chart(inp: BirthInput) -> Dict[str, Any]:
    return compute_full_chart(**inp.model_dump())


@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "engine": "Swiss Ephemeris 3 (DE441 built-in via pyswisseph3)",
        "ayanamsa_options": AYANAMSA_OPTIONS,
        "house_system_options": HOUSE_SYSTEM_OPTIONS,
        "houses": HOUSE_SIGNIFICATIONS,
    }


@app.get("/api/cities")
def cities(q: str = Query(default="", max_length=80), limit: int = Query(default=20, ge=1, le=50)) -> Dict[str, Any]:
    return {"cities": search_cities(q, limit=limit)}


@app.get("/api/geocode")
def geocode(
    request: Request,
    q: str = Query(default="", max_length=120),
    limit: int = Query(default=10, ge=1, le=20),
    online: bool = Query(default=True),
    date_iso: Optional[str] = Query(default=None, max_length=16),
) -> Dict[str, Any]:
    """Hybrid offline + cached OpenStreetMap Nominatim location autocomplete."""
    _check_rate(request, "geocode", limit=40, window_seconds=60)
    return search_locations(q, limit=limit, online=online, date_iso=date_iso)


@app.get("/api/timezone")
def tz_lookup(lat: float = Query(ge=-89.9, le=89.9), lon: float = Query(ge=-180.0, le=180.0)) -> Dict[str, Any]:
    return {"tz_name": resolve_timezone(lat, lon)}


@app.post("/api/chart")
def api_chart(req: BirthInput) -> Dict[str, Any]:
    try:
        return _run_chart(req)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/match")
def api_match(req: MatchRequest) -> Dict[str, Any]:
    try:
        ca = _run_chart(req.partner_a)
        cb = _run_chart(req.partner_b)
        return compute_compatibility(
            ca, cb,
            label_a=req.partner_a.name, label_b=req.partner_b.name,
            bride_is=req.bride_is if req.bride_is in ("a", "b", "auto") else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/varshaphala")
def api_varshaphala(req: VarshaphalaRequest) -> Dict[str, Any]:
    if not req.birth.birth_time_known:
        raise HTTPException(status_code=400, detail="Varshaphala requires an exact birth time to determine the birth Lagna and Muntha.")
    try:
        base = _run_chart(req.birth)
        return compute_varshaphala(
            birth_jd=base["meta"]["jd_ut"],
            birth_asc_sign_id=base["houses"]["ascendant"]["sign_id"],
            birth_sun_lon=base["planets"]["Sun"]["longitude"],
            lat=req.birth.lat,
            lon=req.birth.lon,
            tz_name=base["meta"]["timezone"],
            target_year=req.target_year,
            ayanamsa=req.birth.ayanamsa,
            node_mode=req.birth.node_mode,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/transits")
def api_transits(req: TransitsRequest) -> Dict[str, Any]:
    try:
        base = _run_chart(req.birth)
        if req.transit_date_iso:
            if len(req.transit_date_iso) == 10:
                t_dt = datetime.fromisoformat(req.transit_date_iso + "T12:00:00+00:00")
            else:
                t_dt = datetime.fromisoformat(req.transit_date_iso.replace("Z", "+00:00"))
                if t_dt.tzinfo is None:
                    t_dt = t_dt.replace(tzinfo=timezone.utc)
        else:
            t_dt = datetime.now(timezone.utc)
        natal_asc = base["houses"]["ascendant"]["sign_id"] if base.get("houses") else None
        natal_bav = base["ashtakavarga"]["bav"] if base.get("ashtakavarga") else None
        natal_sav = base["ashtakavarga"]["sav"] if base.get("ashtakavarga") else None
        return compute_transits(
            base["planets"], natal_asc, natal_bav, natal_sav, t_dt,
            ayanamsa=req.birth.ayanamsa, node_mode=req.birth.node_mode,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/prashna")
def api_prashna(req: PrashnaRequest) -> Dict[str, Any]:
    tz = req.tz_name or resolve_timezone(req.lat, req.lon)
    return compute_prashna(
        lat=req.lat, lon=req.lon, tz_name=tz,
        query_house=req.query_house, question=req.question,
        ayanamsa=req.ayanamsa, node_mode=req.node_mode,
    )


@app.post("/api/muhurta")
def api_muhurta(req: MuhurtaRequest) -> Dict[str, Any]:
    tz = req.tz_name or resolve_timezone(req.lat, req.lon)
    nak_id = None
    sign_id = None
    if req.birth is not None:
        base = _run_chart(req.birth)
        nak_id = base["planets"]["Moon"]["nakshatra_id"]
        sign_id = base["planets"]["Moon"]["sign_id"]
    return scan_muhurta(
        start_date_iso=req.start_date_iso,
        days=req.days,
        lat=req.lat, lon=req.lon, tz_name=tz,
        natal_moon_nak_id=nak_id,
        natal_moon_sign_id=sign_id,
        ayanamsa=req.ayanamsa,
    )


@app.post("/api/panchanga")
def api_panchanga(req: PanchangaRequest) -> Dict[str, Any]:
    tz = req.tz_name or resolve_timezone(req.lat, req.lon)
    utc_dt, warnings = local_to_utc(req.year, req.month, req.day, req.hour, req.minute, 0, tz)
    jd = utc_to_jd(utc_dt)
    st = calc_sunrise_sunset(jd, req.lat, req.lon, tz)
    data = compute_panchanga(jd, req.lat, req.lon, tz, ayanamsa=req.ayanamsa, sun_times=st)
    data["warnings"] = warnings
    data["timezone"] = tz
    return data


@app.post("/api/ephemeris_positions")
def api_ephemeris_positions(
    date_iso: str = Query(default="2027-01-01"),
    ayanamsa: str = Query(default="lahiri"),
    node_mode: str = Query(default="mean"),
) -> Dict[str, Any]:
    """Ultra-lightweight planetary longitude lookup for smooth 60fps Cosmic Orrery scrubbing."""
    try:
        y, m, d = [int(x) for x in date_iso[:10].split("-")]
        dt = datetime(y, m, d, 12, 0, 0, tzinfo=timezone.utc)
        jd = utc_to_jd(dt)
        return {"date_iso": date_iso[:10], "planets": calc_compact_positions(jd, ayanamsa=ayanamsa, node_mode=node_mode)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/sensitivity")
def api_sensitivity(req: BirthInput) -> Dict[str, Any]:
    """Evaluate ±15 minute birth-time sensitivity across Lagna, D9, D10, and D60."""
    tz = req.tz_name or resolve_timezone(req.lat, req.lon)
    base_utc, _ = local_to_utc(req.year, req.month, req.day, req.hour, req.minute, req.second, tz, fold=req.dst_fold)
    ctx = make_context(req.ayanamsa)
    offsets = [-15, -10, -5, -2, -1, 0, 1, 2, 5, 10, 15]
    samples = []
    base_row = None
    for off in offsets:
        dt = base_utc + timedelta(minutes=off)
        jd = utc_to_jd(dt)
        hs = calc_houses(jd, req.lat, req.lon, ayanamsa=req.ayanamsa, house_system="whole_sign", ctx=ctx)
        asc_lon = hs["ascendant"]["longitude"]
        d1_s = hs["ascendant"]["sign_id"]
        d9_s, _, _ = _varga_sign(asc_lon, "D9", req.hora_mode)
        d10_s, _, _ = _varga_sign(asc_lon, "D10", req.hora_mode)
        d60_s, _, d60_deity = _varga_sign(asc_lon, "D60", req.hora_mode)
        from zoneinfo import ZoneInfo
        local_lbl = dt.astimezone(ZoneInfo(tz)).strftime("%H:%M")
        row = {
            "offset_min": off,
            "local_time": local_lbl,
            "d1": SIGN_NAMES[d1_s],
            "d1_dms": hs["ascendant"]["dms"],
            "d9": SIGN_NAMES[d9_s],
            "d10": SIGN_NAMES[d10_s],
            "d60": SIGN_NAMES[d60_s],
            "d60_deity": d60_deity,
        }
        if off == 0:
            base_row = row
        samples.append(row)

    for r in samples:
        r["d1_changed"] = r["d1"] != base_row["d1"]
        r["d9_changed"] = r["d9"] != base_row["d9"]
        r["d10_changed"] = r["d10"] != base_row["d10"]
        r["d60_changed"] = (r["d60"] != base_row["d60"]) or (r["d60_deity"] != base_row["d60_deity"])

    return {
        "base": base_row,
        "samples": samples,
        "stability": {
            "d1_stable": all(not r["d1_changed"] for r in samples),
            "d9_stable": all(not r["d9_changed"] for r in samples),
            "d10_stable": all(not r["d10_changed"] for r in samples),
            "d60_stable": all(not r["d60_changed"] for r in samples),
        },
    }


@app.post("/api/playbook")
def api_playbook(
    req: BirthInput,
    md: Optional[str] = Query(default=None),
    ad: Optional[str] = Query(default=None),
    pd: Optional[str] = Query(default=None),
) -> Dict[str, Any]:
    """Generate dynamic chart-driven Remedies & Life Playbook synced to any active MD/AD/PD."""
    chart = _run_chart(req)
    return build_playbook(chart, active_md_override=md, active_ad_override=ad, active_pd_override=pd)


@app.post("/api/daily_weather")
def api_daily_weather(req: DailyWeatherRequest) -> Dict[str, Any]:
    """Today's Personal Cosmic Weather (0-100), Smart Muhurta Windows, and Slow-Transit Tracker."""
    base = _run_chart(req.birth)
    d_iso = req.date_iso or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return compute_daily_weather(
        base, d_iso, req.birth.lat, req.birth.lon, base["meta"]["timezone"],
        ayanamsa=req.birth.ayanamsa, node_mode=req.birth.node_mode,
    )


@app.post("/api/synastry")
def api_synastry(req: MatchRequest) -> Dict[str, Any]:
    """Enhanced 2-Chart Synastry Studio (Romance / Co-Founder / Friendship) + Dual-Ring aspect vectors."""
    ca = _run_chart(req.partner_a)
    cb = _run_chart(req.partner_b)
    return compute_synastry(
        ca, cb,
        label_a=req.partner_a.name, label_b=req.partner_b.name,
        mode=req.mode,
        bride_is=req.bride_is if req.bride_is in ("a", "b", "auto") else None,
        reading_depth=req.reading_depth if req.reading_depth in ("plain", "balanced", "scholar") else "balanced",
    )


@app.get("/api/guided_questions")
def api_guided_questions() -> Dict[str, Any]:
    return {"questions": GUIDED_QUESTIONS}


@app.post("/api/ask_guided")
def api_ask_guided(req: GuidedQARequest) -> Dict[str, Any]:
    base = _run_chart(req.birth)
    natal_asc = base["houses"]["ascendant"]["sign_id"] if base.get("houses") else None
    natal_bav = base["ashtakavarga"]["bav"] if base.get("ashtakavarga") else None
    natal_sav = base["ashtakavarga"]["sav"] if base.get("ashtakavarga") else None
    tr = compute_transits(
        base["planets"], natal_asc, natal_bav, natal_sav, datetime.now(timezone.utc),
        ayanamsa=req.birth.ayanamsa, node_mode=req.birth.node_mode,
    )
    return answer_guided_question(base, req.question_id, transits=tr)


@app.post("/api/event_context")
def api_event_context(req: EventContextRequest) -> Dict[str, Any]:
    """Retrospective breakdown for a pinned life event date: MD/AD/PD, Jupiter/Saturn transits & Muntha."""
    b_data = req.birth.model_dump()
    b_data["ref_date_iso"] = req.event_date_iso[:10]
    chart = compute_full_chart(**b_data)
    y, m, d = [int(x) for x in req.event_date_iso[:10].split("-")]
    dt_utc = datetime(y, m, d, 12, 0, 0, tzinfo=timezone.utc)
    jd = utc_to_jd(dt_utc)
    t_pls = calc_all_planets(jd, ayanamsa=req.birth.ayanamsa, node_mode=req.birth.node_mode)
    asc_s = chart["houses"]["ascendant"]["sign_id"] if chart.get("houses") else None
    moon_s = chart["planets"]["Moon"]["sign_id"]
    birth_yr = req.birth.year
    age_yrs = max(0, y - birth_yr)
    muntha_sign = SIGN_NAMES[(asc_s + age_yrs) % 12] if asc_s is not None else None
    return {
        "event_date": req.event_date_iso[:10],
        "active_dasha": (chart.get("dashas") or {}).get("vimshottari", {}).get("active"),
        "jupiter": {
            "sign": t_pls["Jupiter"]["sign"],
            "house_from_lagna": ((t_pls["Jupiter"]["sign_id"] - asc_s) % 12) + 1 if asc_s is not None else None,
            "house_from_moon": ((t_pls["Jupiter"]["sign_id"] - moon_s) % 12) + 1,
        },
        "saturn": {
            "sign": t_pls["Saturn"]["sign"],
            "house_from_lagna": ((t_pls["Saturn"]["sign_id"] - asc_s) % 12) + 1 if asc_s is not None else None,
            "house_from_moon": ((t_pls["Saturn"]["sign_id"] - moon_s) % 12) + 1,
        },
        "muntha_sign": muntha_sign,
        "age_approx": age_yrs,
    }


@app.get("/api/ai/models")
def api_ai_models(
    provider: str = Query(default="openrouter"),
    refresh: bool = Query(default=False),
    free_only: bool = Query(default=False),
) -> Dict[str, Any]:
    if provider not in VALID_PROVIDERS:
        raise HTTPException(status_code=400, detail="Provider must be openrouter, gemini, openai, or custom.")
    return list_provider_models(provider=provider, refresh=refresh, free_only=free_only)


@app.post("/api/ai/models")
def api_ai_models_post(req: AIModelsRequest, request: Request) -> Dict[str, Any]:
    """Fetch live provider models using optional BYOK key sent safely in POST body (never query string)."""
    _check_rate(request, "ai_models", limit=20, window_seconds=60)
    if req.provider not in VALID_PROVIDERS:
        raise HTTPException(status_code=400, detail="Provider must be openrouter, gemini, openai, or custom.")
    return list_provider_models(
        provider=req.provider,
        refresh=req.refresh,
        free_only=req.free_only,
        api_key=req.api_key,
        base_url=req.base_url,
    )


@app.post("/api/ai/test")
async def api_ai_test(req: AITestRequest, request: Request) -> Dict[str, Any]:
    """Test OpenRouter / Gemini / OpenAI / custom endpoint connectivity safely without logging secrets."""
    _check_rate(request, "ai_test", limit=15, window_seconds=60)
    if req.provider not in VALID_PROVIDERS:
        raise HTTPException(status_code=400, detail="Provider must be openrouter, gemini, openai, or custom.")
    return await test_provider_connection(req.provider, req.api_key, model=req.model, base_url=req.base_url)


@app.post("/api/ai/interpret")
async def api_ai_interpret(req: AIInterpretRequest, request: Request) -> Dict[str, Any]:
    """Grounded AI Q&A (any provider/model) with deterministic offline fallback & placement check."""
    _check_rate(request, "ai_interpret", limit=25, window_seconds=60)
    if req.provider not in VALID_PROVIDERS:
        raise HTTPException(status_code=400, detail="Provider must be openrouter, gemini, openai, or custom.")
    chart = _run_chart(req.birth)
    try:
        return await run_grounded_ai(
            chart,
            req.question,
            provider=req.provider,
            api_key=req.api_key,
            model=req.model,
            base_url=req.base_url,
            reading_depth=req.reading_depth,
            history=req.history,
        )
    except httpx.HTTPStatusError as exc:
        code = exc.response.status_code if exc.response is not None else 502
        msg = (
            "Invalid or unauthorized API key. Please check AI Settings."
            if code in (401, 403)
            else "Selected model was not found or unavailable."
            if code == 404
            else "AI provider rate limit or quota reached."
            if code == 429
            else f"AI provider returned HTTP {code}."
        )
        raise HTTPException(status_code=502, detail=msg) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"AI provider connection error ({exc.__class__.__name__}).") from exc
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/api/export/modules")
def api_export_modules() -> Dict[str, Any]:
    return {"modules": [{"id": k, "title": v} for k, v in MODULE_TITLES.items()]}


@app.post("/api/export/pdf")
def api_export_pdf(req: ExportPdfRequest, request: Request) -> Response:
    """Generate complete or module-specific structured vector PDF (with HarfBuzz Hindi/Devanagari)."""
    _check_rate(request, "export_pdf", limit=20, window_seconds=60)
    if req.module not in MODULE_TITLES:
        raise HTTPException(status_code=400, detail=f"Unknown export module: {req.module}")
    if req.depth not in ("plain", "balanced", "scholar"):
        raise HTTPException(status_code=400, detail="Depth must be plain, balanced, or scholar.")
    if req.lang not in ("en", "hi"):
        raise HTTPException(status_code=400, detail="Language must be en or hi.")
    if req.chart_style not in ("north", "south", "east"):
        raise HTTPException(status_code=400, detail="Chart style must be north, south, or east.")

    try:
        chart = _run_chart(req.birth)
        d_iso = req.date_iso or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        daily_weather = None
        varshaphala = None
        synastry = None

        if req.module in ("complete", "today", "gochara"):
            try:
                daily_weather = compute_daily_weather(
                    chart, d_iso, req.birth.lat, req.birth.lon, chart["meta"]["timezone"],
                    ayanamsa=req.birth.ayanamsa, node_mode=req.birth.node_mode,
                )
            except Exception:
                daily_weather = None

        if req.module in ("complete", "yearahead") and req.birth.birth_time_known and chart.get("houses"):
            yr = req.target_year or int(d_iso[:4])
            try:
                varshaphala = compute_varshaphala(
                    birth_jd=chart["meta"]["jd_ut"],
                    birth_asc_sign_id=chart["houses"]["ascendant"]["sign_id"],
                    birth_sun_lon=chart["planets"]["Sun"]["longitude"],
                    lat=req.birth.lat,
                    lon=req.birth.lon,
                    tz_name=chart["meta"]["timezone"],
                    target_year=yr,
                    ayanamsa=req.birth.ayanamsa,
                    node_mode=req.birth.node_mode,
                )
            except Exception:
                varshaphala = None

        if req.module in ("complete", "synastry", "milan", "relationship_dossier") and req.partner_b is not None:
            cb = _run_chart(req.partner_b)
            synastry = compute_synastry(
                chart, cb,
                label_a=req.birth.name, label_b=req.partner_b.name,
                mode=req.synastry_mode,
                bride_is=req.bride_is if req.bride_is in ("a", "b", "auto") else None,
                reading_depth=req.depth,
            )

        pdf_bytes = generate_pdf_report(
            chart,
            module=req.module,
            depth=req.depth,
            lang=req.lang,
            chart_style=req.chart_style,
            include_charts=req.include_charts,
            include_tables=req.include_tables,
            include_technical=req.include_technical,
            include_explanations=req.include_explanations,
            include_ai=req.include_ai,
            include_glossary=req.include_glossary,
            include_references=req.include_references,
            daily_weather=daily_weather,
            varshaphala=varshaphala,
            synastry=synastry,
            ai_history=req.ai_history,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    fname = _safe_filename(f"jyotishveda_{req.birth.name}_{req.module}_{req.lang}", "pdf")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.post("/api/export/csv")
def api_export_csv(req: ExportCsvRequest, request: Request) -> Response:
    _check_rate(request, "export_csv", limit=40, window_seconds=60)
    if req.dataset not in ("planets", "shadbala", "ashtakavarga", "dashas", "yogas"):
        raise HTTPException(status_code=400, detail="Unknown CSV dataset.")
    chart = _run_chart(req.birth)
    data = export_csv_bytes(chart, dataset=req.dataset)
    fname = _safe_filename(f"jyotishveda_{req.birth.name}_{req.dataset}", "csv")
    return Response(
        content=data,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


@app.post("/api/export/json")
def api_export_json(req: ExportJsonRequest, request: Request) -> Response:
    _check_rate(request, "export_json", limit=40, window_seconds=60)
    chart = _run_chart(req.birth)
    data = export_json_bytes(chart, extras=req.extras)
    fname = _safe_filename(f"jyotishveda_{req.birth.name}_complete", "json")
    return Response(
        content=data,
        media_type="application/json; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )


# ---------------------------------------------------------------------------
# Production Static SPA Serving (used by monolithic Docker / Render / Railway)
# ---------------------------------------------------------------------------
_STATIC_DIR = Path(os.getenv("STATIC_DIR", str(Path(__file__).resolve().parent / "static"))).resolve()
if (_STATIC_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=str(_STATIC_DIR / "assets")), name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    index_file = _STATIC_DIR / "index.html"
    if not index_file.is_file():
        raise HTTPException(status_code=404, detail="Frontend bundle not built. Set STATIC_DIR or run Docker build.")
    if full_path:
        candidate = (_STATIC_DIR / full_path).resolve()
        if candidate.is_file() and candidate.is_relative_to(_STATIC_DIR):
            return FileResponse(str(candidate))
    return FileResponse(str(index_file))
