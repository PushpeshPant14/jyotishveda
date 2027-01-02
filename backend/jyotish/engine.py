"""Master Vedic Astrology (Jyotisha) computation orchestrator.

Strictly enforces honesty guards:
- If birth_time_known is False, Ascendant, Houses, Bhava Chalit, Shodashvarga (D2-D60),
  Shadbala, Bhavabala, Ashtakavarga, Arudhas, KP Cusps, and time-sensitive Dashas are
  explicitly withheld (set to None / guarded) instead of faking a noon chart.
- Every computed metric includes its exact ayanamsa, node mode, and house system metadata.
"""

from __future__ import annotations

from collections import OrderedDict
from copy import deepcopy
from datetime import datetime, timezone
import threading
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

from .cities import get_city_elevation
from .constants import PLANET_OWNED_SIGNS, SEVEN_PLANETS, SIGN_LORDS, SIGN_NAMES
from .dashas import (
    check_conditional_dashas,
    compute_ashtottari,
    compute_jaimini_chara_dasha,
    compute_vimshottari,
    compute_yogini,
)
from .ephemeris import (
    calc_all_planets,
    calc_houses,
    calc_sunrise_sunset,
    calc_upagrahas_and_special_lagnas,
    get_audit_telemetry,
    get_ayanamsa_ut,
    jd_to_utc,
    local_to_utc,
    make_context,
    resolve_timezone,
    utc_to_jd,
)
from .insights import build_audit_checks, build_insights
from .interpretations import generate_grounded_reading
from .playbook import build_playbook
from .jaimini import compute_jaimini
from .kp import compute_kp_chart
from .nadi_tajika_lalkitab import compute_bhrigu_nadi, compute_lal_kitab
from .panchanga import compute_panchanga
from .parashari import (
    assign_bhava_chalit,
    compute_ashtakavarga,
    compute_dignities_and_states,
    compute_graha_aspects,
    compute_maitri,
    compute_shadbala_and_bhavabala,
)
from .vargas import compute_all_vargas
from .yogas import compute_yogas


_CHART_CACHE: "OrderedDict[Tuple[Any, ...], Dict[str, Any]]" = OrderedDict()
_CHART_CACHE_LOCK = threading.Lock()
_CHART_CACHE_MAX = 128


def compute_full_chart(
    *,
    name: str = "Chart",
    year: int,
    month: int,
    day: int,
    hour: int = 12,
    minute: int = 0,
    second: int = 0,
    lat: float,
    lon: float,
    tz_name: Optional[str] = None,
    location_label: str = "",
    birth_time_known: bool = True,
    ayanamsa: str = "lahiri",
    node_mode: str = "mean",
    house_system: str = "whole_sign",
    hora_mode: str = "parashari",
    dasha_year_days: float = 365.2425,
    include_node_aspects: bool = True,
    dst_fold: int = 0,
    ref_date_iso: Optional[str] = None,
    elevation_m: Optional[float] = None,
    gender: str = "unspecified",
) -> Dict[str, Any]:
    """Compute the complete multi-tradition Ancient Vedic Astrology profile (LRU-cached)."""
    clean_gender = gender.lower() if isinstance(gender, str) and gender.lower() in ("male", "female") else "unspecified"
    cache_key = (
        year, month, day, hour if birth_time_known else -1, minute if birth_time_known else -1,
        second if birth_time_known else -1, round(lat, 5), round(lon, 5), tz_name or "",
        bool(birth_time_known), ayanamsa, node_mode, house_system, hora_mode,
        float(dasha_year_days), bool(include_node_aspects), int(dst_fold),
        ref_date_iso or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        round(elevation_m, 1) if elevation_m is not None else None,
        clean_gender,
    )
    with _CHART_CACHE_LOCK:
        hit = _CHART_CACHE.get(cache_key)
        if hit is not None:
            _CHART_CACHE.move_to_end(cache_key)
            cloned = deepcopy(hit)
            cloned["meta"]["name"] = name
            if location_label:
                cloned["meta"]["location"] = location_label
            return cloned

    warnings: List[str] = []
    tz = tz_name or resolve_timezone(lat, lon, "UTC")

    eff_hour, eff_min, eff_sec = (hour, minute, second) if birth_time_known else (12, 0, 0)
    if not birth_time_known:
        warnings.append(
            "Birth time marked UNKNOWN: Planetary signs are evaluated at local noon as a "
            "rough reference. Ascendant, Bhavas, Vargas (D2–D60), Shadbala, Ashtakavarga, "
            "Arudha Padas, KP Cusps, and time-sensitive Dashas are intentionally hidden."
        )

    utc_dt, dst_warnings = local_to_utc(year, month, day, eff_hour, eff_min, eff_sec, tz, fold=dst_fold)
    warnings.extend(dst_warnings)

    jd_ut = utc_to_jd(utc_dt)
    ctx = make_context(ayanamsa)
    elev_m = elevation_m if elevation_m is not None else get_city_elevation(lat, lon)
    audit_telemetry = get_audit_telemetry(jd_ut, lat, lon, elev_m, ayanamsa, node_mode, ctx=ctx)
    ayanamsa_deg = audit_telemetry["ayanamsa_deg"]

    ref_utc = datetime.now(timezone.utc)
    if ref_date_iso:
        try:
            ry, rm, rd = [int(x) for x in ref_date_iso.split("-")]
            ref_utc = datetime(ry, rm, rd, 12, 0, 0, tzinfo=timezone.utc)
        except Exception:
            pass

    sun_times = calc_sunrise_sunset(jd_ut, lat, lon, tz, elev=elev_m, ctx=ctx)
    if sun_times.get("polar_warning"):
        warnings.append(sun_times["polar_warning"])

    planets = calc_all_planets(jd_ut, ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)
    panchanga = compute_panchanga(jd_ut, lat, lon, tz, ayanamsa=ayanamsa, sun_times=sun_times, ctx=ctx)

    # Check if Moon/Tithi/Nakshatra change sign/boundary across the calendar day when birth time is unknown
    if not birth_time_known:
        utc_start, _ = local_to_utc(year, month, day, 0, 1, 0, tz)
        utc_end, _ = local_to_utc(year, month, day, 23, 59, 0, tz)
        m_start = calc_all_planets(utc_to_jd(utc_start), ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)["Moon"]
        m_end = calc_all_planets(utc_to_jd(utc_end), ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)["Moon"]
        if m_start["sign"] != m_end["sign"]:
            warnings.append(
                f"Moon changes sign on this date ({m_start['sign']} → {m_end['sign']}); "
                "Janma Rashi cannot be finalized without birth time."
            )
        if m_start["nakshatra"] != m_end["nakshatra"]:
            warnings.append(
                f"Moon changes Nakshatra on this date ({m_start['nakshatra']} → {m_end['nakshatra']})."
            )

    # Maitri, Dignities, Graha Aspects work even without birth time
    maitri = compute_maitri(planets)
    states = compute_dignities_and_states(planets, maitri)
    aspects = compute_graha_aspects(planets, include_node_aspects=include_node_aspects)

    houses = None
    bhava_chalit = None
    upagrahas_lagnas = None
    vargas_data = None
    shadbala_data = None
    ashtakavarga = None
    yogas = None
    jaimini = None
    kp = None
    bhrigu_nadi = None
    lal_kitab = None
    dashas: Dict[str, Any] = {}

    if birth_time_known:
        houses = calc_houses(jd_ut, lat, lon, ayanamsa=ayanamsa, house_system=house_system, ctx=ctx)
        warnings.extend(houses["warnings"])
        asc_lon = houses["ascendant"]["longitude"]
        asc_sign_id = houses["ascendant"]["sign_id"]

        # Annotate planets with Whole Sign house & owned houses!
        for p_name, pd in planets.items():
            pd["house"] = ((pd["sign_id"] - asc_sign_id) % 12) + 1
            owned_houses = [((s - asc_sign_id) % 12) + 1 for s in PLANET_OWNED_SIGNS[p_name] if p_name in SEVEN_PLANETS]
            pd["owned_houses"] = sorted(owned_houses)

        bhava_chalit = assign_bhava_chalit(planets, houses["sripati_bhavas"], asc_sign_id)
        for p_name in planets:
            planets[p_name]["chalit_house"] = bhava_chalit[p_name]["chalit_house"]
            planets[p_name]["chalit_shifted"] = bhava_chalit[p_name]["shifted"]

        upagrahas_lagnas = calc_upagrahas_and_special_lagnas(
            jd_ut, lat, lon, tz, sun_times, planets, asc_lon, ayanamsa=ayanamsa, ctx=ctx
        )
        vargas_data = compute_all_vargas(planets, asc_lon=asc_lon, hora_mode=hora_mode)
        shadbala_data = compute_shadbala_and_bhavabala(
            planets, houses, vargas_data, maitri, sun_times,
            is_day=sun_times["is_day_birth"],
            weekday_idx=panchanga["vara"]["weekday_index"],
            jd_ut=jd_ut,
        )
        ashtakavarga = compute_ashtakavarga(planets, asc_sign_id)
        yogas = compute_yogas(planets, asc_sign_id, states, aspects)
        jaimini = compute_jaimini(planets, asc_sign_id, vargas_data["vargas"]["D9"]["placements"])
        kp = compute_kp_chart(jd_ut, lat, lon, weekday_lord=panchanga["vara"]["lord"], node_mode=node_mode)
        warnings.extend(kp.get("warnings", []))

        paksha_shukla = panchanga["tithi"]["index"] <= 15
        dashas = {
            "vimshottari": compute_vimshottari(planets["Moon"]["longitude"], utc_dt, year_days=dasha_year_days, ref_utc=ref_utc),
            "yogini": compute_yogini(planets["Moon"]["longitude"], utc_dt, year_days=dasha_year_days, ref_utc=ref_utc),
            "ashtottari": compute_ashtottari(
                planets["Moon"]["longitude"], utc_dt, asc_sign_id, planets["Rahu"]["sign_id"],
                sun_times["is_day_birth"], paksha_shukla, year_days=dasha_year_days, ref_utc=ref_utc,
            ),
            "chara": compute_jaimini_chara_dasha(planets, asc_sign_id, utc_dt, year_days=dasha_year_days, ref_utc=ref_utc),
            "conditional": check_conditional_dashas(planets, asc_sign_id, planets["Moon"]["longitude"], sun_times["is_day_birth"], paksha_shukla),
        }
        bhrigu_nadi = compute_bhrigu_nadi(planets, asc_sign_id)
        lal_kitab = compute_lal_kitab(planets, asc_sign_id)
    else:
        # Still provide directional Nadi trines (sign-only) without BCP houses
        bhrigu_nadi = compute_bhrigu_nadi(planets, None)

    chart: Dict[str, Any] = {
        "meta": {
            "name": name,
            "input_local": f"{year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}:{second:02d}" if birth_time_known else f"{year:04d}-{month:02d}-{day:02d} (Time Unknown)",
            "utc": utc_dt.isoformat(),
            "jd_ut": round(jd_ut, 6),
            "timezone": tz,
            "location": location_label or f"{lat:.4f}, {lon:.4f}",
            "lat": lat,
            "lon": lon,
            "birth_time_known": birth_time_known,
            "ayanamsa": ayanamsa,
            "ayanamsa_deg": round(ayanamsa_deg, 6),
            "ayanamsa_dms": audit_telemetry["ayanamsa_dms"],
            "node_mode": node_mode,
            "house_system": house_system,
            "hora_mode": hora_mode,
            "dasha_year_days": dasha_year_days,
            "dst_fold": dst_fold,
            "elevation_m": elev_m,
            "gender": clean_gender,
            "engine": audit_telemetry["ephemeris_engine"],
            "warnings": warnings,
        },
        "audit": audit_telemetry,
        "panchanga": panchanga,
        "planets": planets,
        "houses": houses,
        "bhava_chalit": bhava_chalit,
        "upagrahas_lagnas": upagrahas_lagnas,
        "maitri": maitri,
        "states": states,
        "aspects": aspects,
        "vargas": vargas_data,
        "shadbala": shadbala_data,
        "ashtakavarga": ashtakavarga,
        "yogas": yogas,
        "jaimini": jaimini,
        "kp": kp,
        "dashas": dashas,
        "bhrigu_nadi": bhrigu_nadi,
        "lal_kitab": lal_kitab,
    }
    chart["interpretations"] = generate_grounded_reading(chart)
    chart["insights"] = build_insights(chart)
    chart["playbook"] = build_playbook(chart)
    chart["audit"]["checks"] = build_audit_checks(chart)
    with _CHART_CACHE_LOCK:
        _CHART_CACHE[cache_key] = deepcopy(chart)
        while len(_CHART_CACHE) > _CHART_CACHE_MAX:
            _CHART_CACHE.popitem(last=False)
    return chart
