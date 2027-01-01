"""Classical Vedic Panchanga (Five Limbs of Time) & Daily Muhurta windows.

Computes Tithi, Vara (sunrise-to-sunrise), Nakshatra, Yoga, Karana with exact
end-times via numerical bisection on Swiss Ephemeris 3, plus Rahu Kaal, Yamaganda,
Gulika Kaal, Abhijit Muhurta, Brahma Muhurta, Choghadiya, Planetary Horas,
Paksha, Masa (Amanta & Purnimanta), Ritu, Ayana, and Samvatsara.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

from .constants import (
    CHALDEAN_ORDER,
    CHOGHADIYA_QUALITIES,
    FIXED_KARANAS,
    MASA_NAMES,
    MOVABLE_KARANAS,
    NAKSHATRA_SPAN,
    NAKSHATRAS,
    NITYA_YOGA_NAMES,
    RITU_NAMES,
    SAMVATSARA_NAMES,
    TITHI_NAMES,
    VARA_NAMES,
)
from .ephemeris import calc_planet_sidereal, calc_sunrise_sunset, jd_to_utc, make_context, norm360


def _sun_moon_diff(jd: float, ayanamsa: str, ctx: Any) -> float:
    s = calc_planet_sidereal(jd, "Sun", ayanamsa=ayanamsa, ctx=ctx)["longitude"]
    m = calc_planet_sidereal(jd, "Moon", ayanamsa=ayanamsa, ctx=ctx)["longitude"]
    return norm360(m - s)


def _sun_moon_sum(jd: float, ayanamsa: str, ctx: Any) -> float:
    s = calc_planet_sidereal(jd, "Sun", ayanamsa=ayanamsa, ctx=ctx)["longitude"]
    m = calc_planet_sidereal(jd, "Moon", ayanamsa=ayanamsa, ctx=ctx)["longitude"]
    return norm360(m + s)


def _moon_lon(jd: float, ayanamsa: str, ctx: Any) -> float:
    return calc_planet_sidereal(jd, "Moon", ayanamsa=ayanamsa, ctx=ctx)["longitude"]


def _bisect_boundary(fn, jd_start: float, current_idx: int, step_deg: float, max_days: float = 1.6) -> Optional[float]:
    """Find the Julian Day when floor(fn(jd)/step_deg) leaves current_idx."""
    target = (current_idx + 1) * step_deg
    lo = jd_start
    # Step forward in 1-hour increments until index changes
    hi = None
    dt = 1.0 / 24.0
    t = jd_start
    while t - jd_start < max_days:
        t_next = t + dt
        val = fn(t_next)
        if int(val // step_deg) != current_idx:
            lo = t
            hi = t_next
            break
        t = t_next
    if hi is None:
        return None
    # Bisect to ~5 seconds precision (1e-4 day ≈ 8.6s; 20 iters ≈ 0.003s)
    for _ in range(18):
        mid = (lo + hi) * 0.5
        if int(fn(mid) // step_deg) == current_idx:
            lo = mid
        else:
            hi = mid
    return hi


def _fmt_local(jd: Optional[float], tz_name: str) -> Optional[str]:
    if jd is None:
        return None
    return jd_to_utc(jd).astimezone(ZoneInfo(tz_name)).isoformat()


def _karana_name(karana_idx: int) -> str:
    karana_idx = karana_idx % 60
    if karana_idx in FIXED_KARANAS:
        return FIXED_KARANAS[karana_idx]
    return MOVABLE_KARANAS[(karana_idx - 1) % 7]


def _choghadiya_schedule(weekday_idx: int, sunrise_jd: float, sunset_jd: float, next_sunrise_jd: float, tz_name: str) -> Dict[str, List[Dict]]:
    """Day & Night Choghadiya (8 equal parts each) starting from Vedic sunrise."""
    day_order = ["Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog"]
    night_order = ["Shubh", "Amrit", "Char", "Rog", "Kaal", "Labh", "Udveg"]
    # Starting index per weekday (Sun=0..Sat=6)
    day_start_map = {0: 0, 1: 3, 2: 6, 3: 2, 4: 5, 5: 1, 6: 4}
    night_start_map = {0: 0, 1: 2, 2: 4, 3: 6, 4: 1, 5: 3, 6: 5}

    day_span = (sunset_jd - sunrise_jd) / 8.0
    ds = day_start_map[weekday_idx]
    day_slots = []
    for i in range(8):
        name = day_order[(ds + i) % 7]
        s_jd = sunrise_jd + i * day_span
        e_jd = s_jd + day_span
        day_slots.append({
            "index": i + 1,
            "name": name,
            "quality": CHOGHADIYA_QUALITIES[name],
            "start": _fmt_local(s_jd, tz_name),
            "end": _fmt_local(e_jd, tz_name),
            "start_jd": s_jd,
            "end_jd": e_jd,
        })

    night_span = (next_sunrise_jd - sunset_jd) / 8.0
    ns = night_start_map[weekday_idx]
    night_slots = []
    for i in range(8):
        name = night_order[(ns + i) % 7]
        s_jd = sunset_jd + i * night_span
        e_jd = s_jd + night_span
        night_slots.append({
            "index": i + 1,
            "name": name,
            "quality": CHOGHADIYA_QUALITIES[name],
            "start": _fmt_local(s_jd, tz_name),
            "end": _fmt_local(e_jd, tz_name),
            "start_jd": s_jd,
            "end_jd": e_jd,
        })

    return {"day": day_slots, "night": night_slots}


def _hora_schedule(weekday_idx: int, sunrise_jd: float, sunset_jd: float, next_sunrise_jd: float, tz_name: str) -> List[Dict]:
    day_lord = VARA_NAMES[weekday_idx]["lord"]
    start_idx = CHALDEAN_ORDER.index(day_lord)
    day_hora = (sunset_jd - sunrise_jd) / 12.0
    night_hora = (next_sunrise_jd - sunset_jd) / 12.0
    horas = []
    for i in range(24):
        lord = CHALDEAN_ORDER[(start_idx + i) % 7]
        if i < 12:
            s = sunrise_jd + i * day_hora
            e = s + day_hora
            period = "Day"
        else:
            s = sunset_jd + (i - 12) * night_hora
            e = s + night_hora
            period = "Night"
        horas.append({
            "index": i + 1,
            "period": period,
            "lord": lord,
            "start": _fmt_local(s, tz_name),
            "end": _fmt_local(e, tz_name),
        })
    return horas


def _estimate_samvatsara(local_dt: datetime, masa_idx: int) -> Dict[str, Any]:
    """Shaka Samvat & South Indian Prabhava 60-year Jovian Samvatsara cycle."""
    # Shaka year transitions around Chaitra Shukla Pratipada (approx late March)
    shaka_year = local_dt.year - 78 if (local_dt.month > 3 or (local_dt.month == 3 and local_dt.day >= 22)) else local_dt.year - 79
    vikram_year = shaka_year + 135
    # South Indian cycle anchor: Shaka 1909 (1987-88) = Prabhava (index 0)
    idx = (shaka_year + 11) % 60
    return {
        "shaka_year": shaka_year,
        "vikram_year": vikram_year,
        "samvatsara": SAMVATSARA_NAMES[idx],
        "samvatsara_index": idx + 1,
        "note": "South Indian lunar Shaka Samvatsara convention",
    }


def compute_panchanga(
    jd_ut: float,
    lat: float,
    lon: float,
    tz_name: str,
    ayanamsa: str = "lahiri",
    sun_times: Optional[Dict[str, Any]] = None,
    ctx: Any = None,
    include_boundaries: bool = True,
) -> Dict[str, Any]:
    """Compute complete classical Panchanga for the exact Julian Day and location."""
    c = ctx or make_context(ayanamsa)
    st = sun_times or calc_sunrise_sunset(jd_ut, lat, lon, tz_name, ctx=c)

    sun = calc_planet_sidereal(jd_ut, "Sun", ayanamsa=ayanamsa, ctx=c)
    moon = calc_planet_sidereal(jd_ut, "Moon", ayanamsa=ayanamsa, ctx=c)
    sun_lon = sun["longitude"]
    moon_lon = moon["longitude"]

    # 1. Tithi (12° each)
    diff = norm360(moon_lon - sun_lon)
    tithi_idx = int(diff // 12.0) % 30
    tithi_progress = (diff - tithi_idx * 12.0) / 12.0
    paksha = "Shukla (Waxing)" if tithi_idx < 15 else "Krishna (Waning)"

    # 2. Vara (Vedic weekday determined by sunrise!)
    sr_local = jd_to_utc(st["vedic_sunrise_jd"]).astimezone(ZoneInfo(tz_name))
    weekday_idx = (sr_local.weekday() + 1) % 7  # Sun=0..Sat=6
    vara = VARA_NAMES[weekday_idx]

    # 3. Nakshatra (13°20' each)
    nak_idx = int(moon_lon // NAKSHATRA_SPAN) % 27
    nak_progress = (moon_lon - nak_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
    pada = min(int(nak_progress * 4.0) + 1, 4)
    nak = NAKSHATRAS[nak_idx]

    # 4. Nitya Yoga ((Sun + Moon) / 13°20')
    ms_sum = norm360(sun_lon + moon_lon)
    yoga_idx = int(ms_sum // NAKSHATRA_SPAN) % 27
    yoga_progress = (ms_sum - yoga_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN

    # 5. Karana (half-tithi = 6°)
    karana_idx = int(diff // 6.0) % 60
    karana_progress = (diff - karana_idx * 6.0) / 6.0
    karana_name = _karana_name(karana_idx)

    # Exact end-times via bisection
    tithi_end_jd = _bisect_boundary(lambda j: _sun_moon_diff(j, ayanamsa, c), jd_ut, tithi_idx, 12.0) if include_boundaries else None
    nak_end_jd = _bisect_boundary(lambda j: _moon_lon(j, ayanamsa, c), jd_ut, nak_idx, NAKSHATRA_SPAN) if include_boundaries else None
    yoga_end_jd = _bisect_boundary(lambda j: _sun_moon_sum(j, ayanamsa, c), jd_ut, yoga_idx, NAKSHATRA_SPAN) if include_boundaries else None
    karana_end_jd = _bisect_boundary(lambda j: _sun_moon_diff(j, ayanamsa, c), jd_ut, karana_idx, 6.0) if include_boundaries else None

    # Calendar metadata: Ayana, Ritu, Masa (solar sign of Sun at Amavasya / approximate)
    # Use tropical longitude of Sun for Ayana/Ritu astronomical seasons, sidereal option noted
    sun_trop = sun["tropical_longitude"]
    ayana = "Uttarayana (Northern)" if (sun_trop >= 270.0 or sun_trop < 90.0) else "Dakshinayana (Southern)"
    # Solar month index: sidereal Sun sign 0=Aries -> Vaishakha/Mesha; approximate Amanta masa from Sun sign
    masa_idx = (sun["sign_id"] + 1) % 12 if tithi_idx < 15 else (sun["sign_id"] + 1) % 12
    # Refine: if Krishna paksha, Purnimanta month is 1 ahead of Amanta
    amanta_masa = MASA_NAMES[masa_idx]
    purnimanta_masa = MASA_NAMES[(masa_idx + (1 if tithi_idx >= 15 else 0)) % 12]
    ritu = RITU_NAMES[int(((sun["sign_id"] + 1) % 12) // 2)]
    local_dt = jd_to_utc(jd_ut).astimezone(ZoneInfo(tz_name))
    samvat = _estimate_samvatsara(local_dt, masa_idx)

    # Muhurta windows relative to Vedic day's sunrise/sunset
    sr = st["vedic_sunrise_jd"]
    ss = st["vedic_sunset_jd"]
    nsr = st["vedic_next_sunrise_jd"]
    day_len = ss - sr
    part8 = day_len / 8.0
    part15 = day_len / 15.0

    # Rahu Kaal, Yamaganda, Gulika Kaal (1-indexed 8th parts of daytime)
    rahu_parts = {0: 8, 1: 2, 2: 7, 3: 5, 4: 6, 5: 4, 6: 3}
    yama_parts = {0: 5, 1: 4, 2: 3, 3: 2, 4: 1, 5: 7, 6: 6}
    gulika_parts = {0: 7, 1: 6, 2: 5, 3: 4, 4: 3, 5: 2, 6: 1}

    def _slot(p_idx: int) -> Dict[str, str]:
        s_j = sr + (p_idx - 1) * part8
        e_j = s_j + part8
        return {"start": _fmt_local(s_j, tz_name), "end": _fmt_local(e_j, tz_name), "start_jd": s_j, "end_jd": e_j}

    # Brahma Muhurta: 96 min to 48 min before sunrise
    brahma_s = sr - (96.0 / 1440.0)
    brahma_e = sr - (48.0 / 1440.0)
    # Abhijit Muhurta: 8th of 15 muhurtas of daytime (not auspicious on Wednesdays per some texts)
    abhijit_s = sr + 7 * part15
    abhijit_e = sr + 8 * part15
    # Godhuli Muhurta: 12 min before to 12 min after sunset
    godhuli_s = ss - (12.0 / 1440.0)
    godhuli_e = ss + (12.0 / 1440.0)

    # Panchaka warning: Moon in Dhanishta 2nd half through Revati (293°20' .. 360°)
    is_panchaka = moon_lon >= 293.333333

    choghadiya = _choghadiya_schedule(weekday_idx, sr, ss, nsr, tz_name)
    horas = _hora_schedule(weekday_idx, sr, ss, nsr, tz_name)

    return {
        "tithi": {
            "index": tithi_idx + 1,
            "name": TITHI_NAMES[tithi_idx],
            "paksha": paksha,
            "progress_pct": round(tithi_progress * 100.0, 2),
            "remaining_pct": round((1.0 - tithi_progress) * 100.0, 2),
            "end_local": _fmt_local(tithi_end_jd, tz_name),
        },
        "vara": {**vara, "weekday_index": weekday_idx, "note": "Vedic weekday runs local sunrise to sunrise"},
        "nakshatra": {
            **nak,
            "pada": pada,
            "progress_pct": round(nak_progress * 100.0, 2),
            "remaining_pct": round((1.0 - nak_progress) * 100.0, 2),
            "end_local": _fmt_local(nak_end_jd, tz_name),
        },
        "yoga": {
            "index": yoga_idx + 1,
            "name": NITYA_YOGA_NAMES[yoga_idx],
            "progress_pct": round(yoga_progress * 100.0, 2),
            "end_local": _fmt_local(yoga_end_jd, tz_name),
        },
        "karana": {
            "index": karana_idx + 1,
            "name": karana_name,
            "progress_pct": round(karana_progress * 100.0, 2),
            "is_bhadra": karana_name.startswith("Vishti"),
            "end_local": _fmt_local(karana_end_jd, tz_name),
        },
        "sun_times": {
            "sunrise": st["calendar_sunrise_local"],
            "sunset": st["calendar_sunset_local"],
            "vedic_sunrise": st["vedic_sunrise_local"],
            "is_day": st["is_day_birth"],
            "day_duration_hours": st["day_duration_hours"],
        },
        "calendar": {
            "ayana": ayana,
            "ritu": ritu,
            "amanta_masa": amanta_masa,
            "purnimanta_masa": purnimanta_masa,
            "is_panchaka": is_panchaka,
            **samvat,
        },
        "muhurta_windows": {
            "brahma_muhurta": {"start": _fmt_local(brahma_s, tz_name), "end": _fmt_local(brahma_e, tz_name)},
            "abhijit_muhurta": {
                "start": _fmt_local(abhijit_s, tz_name),
                "end": _fmt_local(abhijit_e, tz_name),
                "note": "Avoided on Wednesdays in some North Indian traditions" if weekday_idx == 3 else "Generally auspicious midday window",
            },
            "godhuli_muhurta": {"start": _fmt_local(godhuli_s, tz_name), "end": _fmt_local(godhuli_e, tz_name)},
            "rahu_kaal": _slot(rahu_parts[weekday_idx]),
            "yamaganda": _slot(yama_parts[weekday_idx]),
            "gulika_kaal": _slot(gulika_parts[weekday_idx]),
        },
        "choghadiya": choghadiya,
        "horas": horas,
        "moon_sun_elongation": round(diff, 4),
    }
