"""Thread-safe Swiss Ephemeris 3 (DE441) astronomical core for Vedic Astrology.

Uses pyswisseph3's isolated Context() per calculation so concurrent requests
with different ayanamsas never leak global state.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import swisseph3 as swe

from .constants import NAKSHATRA_SPAN, NAKSHATRAS, PADA_SPAN, SIGN_LORDS, SIGN_NAMES, SIGN_SANSKRIT

# Swiss Ephemeris sidereal mode mapping
def _sid_mode_map() -> Dict[str, int]:
    return {
        "lahiri": swe.SIDM_LAHIRI,
        "true_citra": getattr(swe, "SIDM_TRUE_CITRA", swe.SIDM_LAHIRI),
        "raman": swe.SIDM_RAMAN,
        "kp": swe.SIDM_KRISHNAMURTI,
        "yukteshwar": swe.SIDM_YUKTESHWAR,
        "pushya": getattr(swe, "SIDM_TRUE_PUSHYA", swe.SIDM_LAHIRI),
        "fagan_bradley": swe.SIDM_FAGAN_BRADLEY,
        "surya_siddhanta": getattr(swe, "SIDM_SURYASIDDHANTA", swe.SIDM_LAHIRI),
    }


def _planet_id_map(node_mode: str = "mean") -> Dict[str, int]:
    node_id = swe.SE_TRUE_NODE if node_mode == "true" else swe.SE_MEAN_NODE
    return {
        "Sun": swe.SE_SUN,
        "Moon": swe.SE_MOON,
        "Mars": swe.SE_MARS,
        "Mercury": swe.SE_MERCURY,
        "Jupiter": swe.SE_JUPITER,
        "Venus": swe.SE_VENUS,
        "Saturn": swe.SE_SATURN,
        "Rahu": node_id,
    }


@lru_cache(maxsize=1)
def _get_tf():
    from timezonefinder import TimezoneFinder
    return TimezoneFinder()


def resolve_timezone(lat: float, lon: float, fallback: str = "UTC") -> str:
    try:
        tz = _get_tf().timezone_at(lat=lat, lng=lon)
        return tz or fallback
    except Exception:
        return fallback


def make_context(ayanamsa: str = "lahiri") -> Any:
    """Create an isolated Swiss Ephemeris 3 context configured with the given ayanamsa."""
    ctx = swe.Context()
    mode = _sid_mode_map().get(ayanamsa, swe.SIDM_LAHIRI)
    ctx.set_sid_mode(mode, 0, 0)
    return ctx


def norm360(deg: float) -> float:
    return deg % 360.0


def dms_str(deg: float) -> str:
    """Format degree within sign (0..30) as DD°MM'SS\"."""
    d_abs = abs(deg)
    d = int(d_abs)
    m_full = (d_abs - d) * 60.0
    m = int(m_full)
    s = (m_full - m) * 60.0
    if s >= 59.995:
        s = 0.0
        m += 1
    if m >= 60:
        m = 0
        d += 1
    sign_prefix = "-" if deg < 0 else ""
    return f"{sign_prefix}{d:02d}°{m:02d}'{s:04.1f}\""


def lon_to_sign_info(lon: float) -> Dict[str, Any]:
    lon = norm360(lon)
    sign_id = int(lon // 30.0) % 12
    deg_in_sign = lon - sign_id * 30.0
    nak_id = int(lon // NAKSHATRA_SPAN) % 27
    deg_in_nak = lon - nak_id * NAKSHATRA_SPAN
    pada = int(deg_in_nak // PADA_SPAN) + 1
    pada = min(max(pada, 1), 4)
    nak = NAKSHATRAS[nak_id]
    return {
        "longitude": round(lon, 6),
        "sign_id": sign_id,
        "sign": SIGN_NAMES[sign_id],
        "sign_sanskrit": SIGN_SANSKRIT[sign_id],
        "sign_lord": SIGN_LORDS[sign_id],
        "degree": round(deg_in_sign, 6),
        "dms": dms_str(deg_in_sign),
        "nakshatra_id": nak_id,
        "nakshatra": nak["name"],
        "nakshatra_lord": nak["lord"],
        "pada": pada,
        "deg_in_nak": round(deg_in_nak, 6),
        "nak_progress": deg_in_nak / NAKSHATRA_SPAN,
    }


def local_to_utc(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int,
    second: int,
    tz_name: str,
    fold: int = 0,
) -> Tuple[datetime, List[str]]:
    """Convert local civil date/time in an IANA timezone to UTC, flagging DST edge cases."""
    warnings: List[str] = []
    tz = ZoneInfo(tz_name)
    naive = datetime(year, month, day, hour, minute, second)
    dt0 = naive.replace(tzinfo=tz, fold=0)
    dt1 = naive.replace(tzinfo=tz, fold=1)
    if dt0.utcoffset() != dt1.utcoffset():
        warnings.append(
            f"Ambiguous DST fall-back time in {tz_name}: two valid UTC offsets exist "
            f"({dt0.utcoffset()} and {dt1.utcoffset()}). Using occurrence fold={fold}."
        )
    chosen = naive.replace(tzinfo=tz, fold=fold)
    utc_dt = chosen.astimezone(timezone.utc)
    # Detect non-existent spring-forward time
    roundtrip = utc_dt.astimezone(tz).replace(tzinfo=None)
    if roundtrip != naive:
        warnings.append(
            f"Non-existent local time during DST spring-forward in {tz_name}; "
            f"adjusted to valid wall time {roundtrip.isoformat()}."
        )
    return utc_dt, warnings


def utc_to_jd(utc_dt: datetime) -> float:
    """Compute Julian Day (UT) from timezone-aware UTC datetime."""
    ut_hour = (
        utc_dt.hour
        + utc_dt.minute / 60.0
        + (utc_dt.second + utc_dt.microsecond / 1_000_000.0) / 3600.0
    )
    return swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, ut_hour, swe.GREG_CAL)


def jd_to_utc(jd: float) -> datetime:
    """Convert Julian Day (UT) to timezone-aware UTC datetime."""
    res = swe.revjul(jd, swe.GREG_CAL)
    y, m, d, hour_f = res[0], res[1], res[2], res[3]
    total_sec = round(hour_f * 3600.0)
    base = datetime(y, m, d, tzinfo=timezone.utc)
    return base + timedelta(seconds=total_sec)


def get_ayanamsa_ut(jd_ut: float, ayanamsa: str = "lahiri", ctx: Any = None, with_nutation: bool = False) -> float:
    c = ctx or make_context(ayanamsa)
    if hasattr(c, "get_ayanamsa_ex_ut"):
        flag = 0 if with_nutation else swe.SEFLG_NONUT
        res = c.get_ayanamsa_ex_ut(jd_ut, flag)
        if isinstance(res, (tuple, list)):
            # pyswisseph3 returns (retflag, ayanamsa_deg)
            return float(res[1]) if len(res) >= 2 and isinstance(res[0], int) else float(res[0])
        return float(res)
    return float(c.get_ayanamsa_ut(jd_ut))


def get_audit_telemetry(jd_ut: float, lat: float, lon: float, elev_m: float, ayanamsa: str, node_mode: str, ctx: Any = None) -> Dict[str, Any]:
    """Return astronomical verification telemetry (JD UT/ET, Delta-T, GMST/LST, Ayanamsa)."""
    c = ctx or make_context(ayanamsa)
    delta_t_days = float(c.deltat(jd_ut)) if hasattr(c, "deltat") else 0.0
    delta_t_sec = delta_t_days * 86400.0
    gmst_hrs = float(c.sidtime(jd_ut)) % 24.0 if hasattr(c, "sidtime") else 0.0
    lst_hrs = (gmst_hrs + lon / 15.0) % 24.0

    def _hrs_to_hms(h: float) -> str:
        hh = int(h)
        mf = (h - hh) * 60.0
        mm = int(mf)
        ss = (mf - mm) * 60.0
        return f"{hh:02d}:{mm:02d}:{ss:04.1f}"

    ayan_no_nut = get_ayanamsa_ut(jd_ut, ayanamsa, ctx=c, with_nutation=False)
    ayan_nut = get_ayanamsa_ut(jd_ut, ayanamsa, ctx=c, with_nutation=True)
    return {
        "ephemeris_engine": "Swiss Ephemeris 3 (DE441 built-in via pyswisseph3)",
        "ephemeris_version": str(getattr(swe, "version", "3.02")),
        "julian_day_ut": round(jd_ut, 6),
        "julian_day_et": round(jd_ut + delta_t_days, 6),
        "delta_t_seconds": round(delta_t_sec, 3),
        "gmst_hms": _hrs_to_hms(gmst_hrs),
        "lst_hms": _hrs_to_hms(lst_hrs),
        "lst_degrees": round(lst_hrs * 15.0, 4),
        "ayanamsa_deg": round(ayan_no_nut, 6),
        "ayanamsa_dms": dms_str(ayan_no_nut),
        "ayanamsa_with_nutation_deg": round(ayan_nut, 6),
        "ayanamsa_with_nutation_dms": dms_str(ayan_nut),
        "node_type": "Mean Node (classical, uniform regression)" if node_mode == "mean" else "True Node (oscillating instantaneous)",
        "sunrise_formula": "Apparent upper-limb + atmospheric refraction (-0.833°), elevation-adjusted",
        "elevation_m": round(elev_m, 1),
        "coordinates": f"{lat:.4f}°N, {lon:.4f}°E",
    }


def _unpack_calc_result(res: Any) -> Tuple[float, float, float, float, float, float]:
    """Normalize pyswisseph3 calc_ut return value to (lon, lat, dist, speed_lon, speed_lat, speed_dist)."""
    if isinstance(res, tuple) and len(res) >= 1 and isinstance(res[0], (tuple, list)):
        xx = res[0]
    else:
        xx = res
    return float(xx[0]), float(xx[1]), float(xx[2]), float(xx[3]), float(xx[4]), float(xx[5])


def _unpack_houses_result(res: Any) -> Tuple[List[float], List[float]]:
    """Normalize pyswisseph3 houses_ex result into 0-indexed cusps[0..11] and ascmc list.

    IMPORTANT: Swiss Ephemeris 3 returns 1-based C-style cusps (13 elements where cusps[1] is House 1).
    We detect both 13-element and 12-element layouts safely.
    """
    cusps_raw, ascmc_raw = res[0], res[1]
    if len(cusps_raw) == 13:
        cusps = [norm360(float(cusps_raw[i])) for i in range(1, 13)]
    else:
        cusps = [norm360(float(cusps_raw[i])) for i in range(12)]
    ascmc = [float(x) for x in ascmc_raw]
    return cusps, ascmc


def calc_planet_sidereal(
    jd_ut: float,
    body_name: str,
    ayanamsa: str = "lahiri",
    node_mode: str = "mean",
    ctx: Any = None,
) -> Dict[str, Any]:
    """Calculate sidereal position, speed, latitude, and retrograde status for a Navagraha."""
    c = ctx or make_context(ayanamsa)
    flags = swe.SEFLG_SWIEPH | swe.SEFLG_SPEED | swe.SEFLG_SIDEREAL
    pmap = _planet_id_map(node_mode)

    if body_name == "Ketu":
        rahu = calc_planet_sidereal(jd_ut, "Rahu", ayanamsa=ayanamsa, node_mode=node_mode, ctx=c)
        ketu_lon = norm360(rahu["longitude"] + 180.0)
        info = lon_to_sign_info(ketu_lon)
        is_rx = bool(rahu["speed_lon"] < 0.0)
        info.update({
            "name": "Ketu",
            "latitude": round(-rahu["latitude"], 6),
            "distance_au": rahu["distance_au"],
            "speed_lon": rahu["speed_lon"],
            "declination": round(-rahu["declination"], 6),
            "tropical_longitude": round(norm360(rahu["tropical_longitude"] + 180.0), 6),
            "is_retrograde": is_rx,
            "show_retro_badge": False if node_mode == "mean" else is_rx,
            "is_mean_node": node_mode == "mean",
        })
        return info

    pid = pmap[body_name]
    res = c.calc_ut(jd_ut, pid, flags)
    lon, lat, dist, speed_lon, _, _ = _unpack_calc_result(res)
    lon = norm360(lon)

    # Also fetch equatorial declination and tropical longitude for transparency
    res_trop = c.calc_ut(jd_ut, pid, swe.SEFLG_SWIEPH | swe.SEFLG_SPEED)
    trop_lon, _, _, _, _, _ = _unpack_calc_result(res_trop)
    res_eq = c.calc_ut(jd_ut, pid, swe.SEFLG_SWIEPH | swe.SEFLG_EQUATORIAL)
    _, dec, _, _, _, _ = _unpack_calc_result(res_eq)

    is_rx = bool(speed_lon < 0.0) if body_name not in ("Sun", "Moon") else False
    is_mean_n = (node_mode == "mean") and (body_name == "Rahu")
    info = lon_to_sign_info(lon)
    info.update({
        "name": body_name,
        "latitude": round(lat, 6),
        "distance_au": round(dist, 6),
        "speed_lon": round(speed_lon, 6),
        "declination": round(dec, 6),
        "tropical_longitude": round(norm360(trop_lon), 6),
        "is_retrograde": is_rx,
        "show_retro_badge": False if (is_mean_n or body_name in ("Sun", "Moon")) else is_rx,
        "is_mean_node": is_mean_n,
    })
    return info


def calc_compact_positions(
    jd_ut: float,
    ayanamsa: str = "lahiri",
    node_mode: str = "mean",
    ctx: Any = None,
) -> Dict[str, Dict[str, Any]]:
    """Ultra-fast sidereal longitude & speed lookup for smooth Cosmic Orrery rotation."""
    c = ctx or make_context(ayanamsa)
    flags = swe.SEFLG_SWIEPH | swe.SEFLG_SPEED | swe.SEFLG_SIDEREAL
    pmap = _planet_id_map(node_mode)
    out: Dict[str, Dict[str, Any]] = {}
    for name, pid in pmap.items():
        lon, _, _, spd, _, _ = _unpack_calc_result(c.calc_ut(jd_ut, pid, flags))
        lon = norm360(lon)
        out[name] = {
            "lon": round(lon, 4),
            "speed": round(spd, 5),
            "sign_id": int(lon // 30.0) % 12,
            "is_rx": (spd < 0.0) if name not in ("Sun", "Moon") else False,
        }
    rahu_lon = out["Rahu"]["lon"]
    out["Ketu"] = {
        "lon": round(norm360(rahu_lon + 180.0), 4),
        "speed": out["Rahu"]["speed"],
        "sign_id": int(norm360(rahu_lon + 180.0) // 30.0) % 12,
        "is_rx": out["Rahu"]["is_rx"],
    }
    return out


def calc_all_planets(
    jd_ut: float,
    ayanamsa: str = "lahiri",
    node_mode: str = "mean",
    ctx: Any = None,
) -> Dict[str, Dict[str, Any]]:
    c = ctx or make_context(ayanamsa)
    names = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    return {name: calc_planet_sidereal(jd_ut, name, ayanamsa=ayanamsa, node_mode=node_mode, ctx=c) for name in names}


def calc_houses(
    jd_ut: float,
    lat: float,
    lon: float,
    ayanamsa: str = "lahiri",
    house_system: str = "whole_sign",
    ctx: Any = None,
) -> Dict[str, Any]:
    """Compute sidereal Ascendant, MC, Vertex, and 12 house cusps + Sripati mid-cusps."""
    c = ctx or make_context(ayanamsa)
    warnings: List[str] = []

    hsys_code = b"P"  # Placidus baseline for angles
    if house_system == "sripati":
        hsys_code = b"O"  # Porphyry (Sripati uses equal division between Asc/MC/Desc/IC quadrants)
    elif house_system == "equal":
        hsys_code = b"E"
    elif house_system == "whole_sign":
        hsys_code = b"W"

    # Guard Placidus near polar circles (|lat| >= 66.0°)
    effective_system = house_system
    if house_system == "placidus" and abs(lat) >= 65.5:
        hsys_code = b"O"
        effective_system = "sripati"
        warnings.append(
            f"Placidus house division breaks down at high latitude ({lat:.2f}°). "
            "Automatically fell back to Sripati/Porphyry quadrant division."
        )

    flags = swe.SEFLG_SIDEREAL
    res = c.houses_ex(jd_ut, lat, lon, hsys_code, flags)
    cusps, ascmc = _unpack_houses_result(res)
    asc = norm360(ascmc[0])
    mc = norm360(ascmc[1])
    vertex = norm360(ascmc[3]) if len(ascmc) > 3 else 0.0

    # Also always compute Sripati Bhava Madhya & Bhava Sandhi (start/end) for Bhava Chalit!
    res_p = c.houses_ex(jd_ut, lat, lon, b"O", flags)
    madhyas, _ = _unpack_houses_result(res_p)
    # In classical Sripati, Porphyry cusps are Bhava Madhyas (midpoints); Sandhis are halfway between adjacent madhyas.
    sripati_bhavas = []
    for i in range(12):
        prev_m = madhyas[(i - 1) % 12]
        cur_m = madhyas[i]
        next_m = madhyas[(i + 1) % 12]
        start_arc = norm360(cur_m - prev_m)
        end_arc = norm360(next_m - cur_m)
        bhava_start = norm360(prev_m + start_arc / 2.0)
        bhava_end = norm360(cur_m + end_arc / 2.0)
        sripati_bhavas.append({
            "house": i + 1,
            "start": round(bhava_start, 6),
            "madhya": round(cur_m, 6),
            "end": round(bhava_end, 6),
            "span": round(norm360(bhava_end - bhava_start), 4),
            "sign_info": lon_to_sign_info(cur_m),
        })

    # Always compute Placidus cusps (if non-polar) for KP module
    if abs(lat) < 65.5:
        res_pl = c.houses_ex(jd_ut, lat, lon, b"P", flags)
        placidus_cusps, _ = _unpack_houses_result(res_pl)
    else:
        placidus_cusps = madhyas

    return {
        "system": effective_system,
        "requested_system": house_system,
        "ascendant": lon_to_sign_info(asc),
        "mc": lon_to_sign_info(mc),
        "vertex": lon_to_sign_info(vertex),
        "cusps": [round(x, 6) for x in cusps],
        "cusp_details": [{"house": i + 1, **lon_to_sign_info(cusps[i])} for i in range(12)],
        "sripati_bhavas": sripati_bhavas,
        "placidus_cusps": [round(x, 6) for x in placidus_cusps],
        "warnings": warnings,
    }


def _find_rise_set(ctx: Any, jd_start: float, lat: float, lon: float, rsmi: int, elev: float = 0.0) -> Optional[float]:
    """Compute apparent topocentric sunrise/sunset using upper limb + atmospheric refraction (-0.833°)."""
    geopos = (lon, lat, elev)
    # Default Swiss Ephemeris rise_trans uses upper solar limb + standard refraction (h = -0.833°)!
    flag_candidates = [
        rsmi,
        rsmi | getattr(swe, "SE_BIT_DISC_CENTER", 0),
    ]
    for flg in flag_candidates:
        try:
            res = ctx.rise_trans(jd_start, swe.SE_SUN, flg, geopos, 1013.25, 20.0)
            if isinstance(res, tuple):
                ret = res[0]
                tret = res[1]
                if ret < 0:
                    return None
                val = tret[0] if isinstance(tret, (tuple, list)) else tret
                if isinstance(val, (int, float)) and val > 0:
                    return float(val)
            elif isinstance(res, (int, float)) and res > 0:
                return float(res)
        except TypeError:
            try:
                res = ctx.rise_trans(jd_start, swe.SE_SUN, None, swe.SEFLG_SWIEPH, flg, geopos, 1013.25, 20.0)
                if isinstance(res, tuple) and res[0] >= 0:
                    tret = res[1]
                    val = tret[0] if isinstance(tret, (tuple, list)) else tret
                    return float(val)
            except Exception:
                continue
        except Exception:
            continue
    return None


def calc_sunrise_sunset(
    jd_ut: float,
    lat: float,
    lon: float,
    tz_name: str,
    elev: float = 0.0,
    ctx: Any = None,
) -> Dict[str, Any]:
    """Find apparent topocentric sunrise (upper limb + atmospheric refraction -0.833°),
    sunset, previous sunrise, and next sunrise relative to birth jd_ut.
    """
    c = ctx or make_context("lahiri")
    utc_dt = jd_to_utc(jd_ut)
    tz = ZoneInfo(tz_name)
    local_dt = utc_dt.astimezone(tz)
    local_midnight = datetime(local_dt.year, local_dt.month, local_dt.day, 0, 0, 0, tzinfo=tz)
    jd_midnight = utc_to_jd(local_midnight.astimezone(timezone.utc))

    sunrise_jd = _find_rise_set(c, jd_midnight, lat, lon, swe.SE_CALC_RISE, elev=elev)
    sunset_jd = _find_rise_set(c, jd_midnight, lat, lon, swe.SE_CALC_SET, elev=elev)
    prev_sunrise_jd = _find_rise_set(c, jd_midnight - 1.0, lat, lon, swe.SE_CALC_RISE, elev=elev)
    next_sunrise_jd = _find_rise_set(c, jd_midnight + 1.0, lat, lon, swe.SE_CALC_RISE, elev=elev)
    prev_sunset_jd = _find_rise_set(c, jd_midnight - 1.0, lat, lon, swe.SE_CALC_SET, elev=elev)

    polar_warning = None
    if sunrise_jd is None or sunset_jd is None:
        polar_warning = "Polar day/night detected: standard sunrise/sunset does not occur on this date; using 06:00/18:00 local approximations."
        sunrise_jd = jd_midnight + 6.0 / 24.0
        sunset_jd = jd_midnight + 18.0 / 24.0
        prev_sunrise_jd = sunrise_jd - 1.0
        next_sunrise_jd = sunrise_jd + 1.0
        prev_sunset_jd = sunset_jd - 1.0

    # Ensure sunset is after sunrise
    if sunset_jd < sunrise_jd:
        sunset_jd = _find_rise_set(c, sunrise_jd, lat, lon, swe.SE_CALC_SET, elev=elev) or (sunrise_jd + 0.5)

    # Determine Vedic day's active sunrise (Vedic day starts at local sunrise!)
    if jd_ut < sunrise_jd:
        vedic_sunrise_jd = prev_sunrise_jd if prev_sunrise_jd and prev_sunrise_jd < jd_ut else sunrise_jd - 1.0
        vedic_sunset_jd = prev_sunset_jd if prev_sunset_jd and prev_sunset_jd > vedic_sunrise_jd else vedic_sunrise_jd + 0.5
        vedic_next_sunrise_jd = sunrise_jd
        is_day_birth = False
    elif jd_ut <= sunset_jd:
        vedic_sunrise_jd = sunrise_jd
        vedic_sunset_jd = sunset_jd
        vedic_next_sunrise_jd = next_sunrise_jd if next_sunrise_jd and next_sunrise_jd > sunset_jd else sunrise_jd + 1.0
        is_day_birth = True
    else:
        vedic_sunrise_jd = sunrise_jd
        vedic_sunset_jd = sunset_jd
        vedic_next_sunrise_jd = next_sunrise_jd if next_sunrise_jd and next_sunrise_jd > sunset_jd else sunrise_jd + 1.0
        is_day_birth = False

    def _fmt(j: Optional[float]) -> Optional[str]:
        if j is None:
            return None
        return jd_to_utc(j).astimezone(tz).isoformat()

    return {
        "calendar_sunrise_jd": sunrise_jd,
        "calendar_sunset_jd": sunset_jd,
        "calendar_sunrise_local": _fmt(sunrise_jd),
        "calendar_sunset_local": _fmt(sunset_jd),
        "vedic_sunrise_jd": vedic_sunrise_jd,
        "vedic_sunset_jd": vedic_sunset_jd,
        "vedic_next_sunrise_jd": vedic_next_sunrise_jd,
        "vedic_sunrise_local": _fmt(vedic_sunrise_jd),
        "vedic_sunset_local": _fmt(vedic_sunset_jd),
        "vedic_next_sunrise_local": _fmt(vedic_next_sunrise_jd),
        "is_day_birth": is_day_birth,
        "day_duration_hours": round((vedic_sunset_jd - vedic_sunrise_jd) * 24.0, 4),
        "night_duration_hours": round((vedic_next_sunrise_jd - vedic_sunset_jd) * 24.0, 4),
        "polar_warning": polar_warning,
    }


def _find_saturn_portion_jd(sun_times: Dict[str, Any], weekday_idx: int, planet_key: str) -> float:
    """Classical BPHS 8-part day/night division for Gulika (Saturn), Kala (Sun), Mrityu (Mars),
    Ardhaprahara (Mercury), Yamaghantaka (Jupiter).
    weekday_idx: 0=Sun, 1=Mon, ..., 6=Sat.
    """
    # Start planet index at sunrise for day, 5th from day-lord for night
    # Order of 8th parts: day-lord, next weekday lord, ..., 8th part is lordless!
    target_weekday = {"Sun": 0, "Moon": 1, "Mars": 2, "Mercury": 3, "Jupiter": 4, "Venus": 5, "Saturn": 6}[planet_key]
    if sun_times["is_day_birth"]:
        start_jd = sun_times["vedic_sunrise_jd"]
        span = sun_times["vedic_sunset_jd"] - start_jd
        start_lord = weekday_idx
    else:
        start_jd = sun_times["vedic_sunset_jd"]
        span = sun_times["vedic_next_sunrise_jd"] - start_jd
        start_lord = (weekday_idx + 4) % 7
    part_idx = (target_weekday - start_lord) % 7  # 0..6
    # Gulika starts at the beginning of Saturn's portion (per standard South Indian / JHora convention)
    return start_jd + (part_idx / 8.0) * span


def calc_upagrahas_and_special_lagnas(
    jd_ut: float,
    lat: float,
    lon: float,
    tz_name: str,
    sun_times: Dict[str, Any],
    planets: Dict[str, Dict[str, Any]],
    asc_lon: float,
    ayanamsa: str = "lahiri",
    ctx: Any = None,
) -> Dict[str, Any]:
    """Compute classical BPHS Aprakashya Grahas (Dhuma..Upaketu), Upagrahas (Gulika, Mandi,
    Kala, Mrityu, Ardhaprahara, Yamaghantaka), and Special Lagnas (Bhava, Hora, Ghati,
    Indu, Sree, Varnada).
    """
    c = ctx or make_context(ayanamsa)
    sun_lon = planets["Sun"]["longitude"]
    moon_lon = planets["Moon"]["longitude"]

    # 5 Mathematical (Aprakashya) Upagrahas — BPHS Ch. 3
    dhuma = norm360(sun_lon + 133.0 + 20.0 / 60.0)
    vyatipata = norm360(360.0 - dhuma)
    parivesha = norm360(vyatipata + 180.0)
    indrachapa = norm360(360.0 - parivesha)
    upaketu = norm360(indrachapa + 16.0 + 40.0 / 60.0)

    # Time-based Upagrahas (rise at start/middle of respective 1/8th part)
    vedic_sunrise_local = jd_to_utc(sun_times["vedic_sunrise_jd"]).astimezone(ZoneInfo(tz_name))
    # Python weekday(): Mon=0..Sun=6 -> convert to Vedic Sun=0..Sat=6
    weekday_idx = (vedic_sunrise_local.weekday() + 1) % 7

    def _asc_at(j: float) -> float:
        res = c.houses_ex(j, lat, lon, b"W", swe.SEFLG_SIDEREAL)
        _, ascmc = _unpack_houses_result(res)
        return norm360(ascmc[0])

    upagraha_lons = {
        "Dhuma": dhuma,
        "Vyatipata": vyatipata,
        "Parivesha": parivesha,
        "Indrachapa": indrachapa,
        "Upaketu": upaketu,
        "Gulika": _asc_at(_find_saturn_portion_jd(sun_times, weekday_idx, "Saturn")),
        "Kala": _asc_at(_find_saturn_portion_jd(sun_times, weekday_idx, "Sun")),
        "Mrityu": _asc_at(_find_saturn_portion_jd(sun_times, weekday_idx, "Mars")),
        "Ardhaprahara": _asc_at(_find_saturn_portion_jd(sun_times, weekday_idx, "Mercury")),
        "Yamaghantaka": _asc_at(_find_saturn_portion_jd(sun_times, weekday_idx, "Jupiter")),
    }
    # Mandi rises at midpoint of Saturn's 1/8th portion (or classical ghatis — noted transparently)
    sat_start = _find_saturn_portion_jd(sun_times, weekday_idx, "Saturn")
    part_span = (
        (sun_times["vedic_sunset_jd"] - sun_times["vedic_sunrise_jd"]) / 8.0
        if sun_times["is_day_birth"]
        else (sun_times["vedic_next_sunrise_jd"] - sun_times["vedic_sunset_jd"]) / 8.0
    )
    upagraha_lons["Mandi"] = _asc_at(sat_start + part_span * 0.5)

    # Special Lagnas (BPHS Ch. 5)
    # Time elapsed since Vedic sunrise in hours
    elapsed_hours = (jd_ut - sun_times["vedic_sunrise_jd"]) * 24.0
    sun_at_sr = calc_planet_sidereal(sun_times["vedic_sunrise_jd"], "Sun", ayanamsa=ayanamsa, ctx=c)["longitude"]
    bhava_lagna = norm360(sun_at_sr + elapsed_hours * 15.0)    # 1 sign per 2 hrs = 15°/hr
    hora_lagna = norm360(sun_at_sr + elapsed_hours * 30.0)     # 1 sign per 1 hr  = 30°/hr
    ghati_lagna = norm360(sun_at_sr + elapsed_hours * 75.0)    # 1 sign per 24m   = 75°/hr (1.25°/min)

    # Sree Lagna (SL): fraction of Moon's nakshatra added as full circle to Ascendant
    moon_info = lon_to_sign_info(moon_lon)
    sree_lagna = norm360(asc_lon + moon_info["nak_progress"] * 360.0)

    # Indu Lagna (IL): sum Kala rays of 9th lord from Lagna & Moon, mod 12 counted from Moon
    kalas = {"Sun": 30, "Moon": 16, "Mars": 6, "Mercury": 8, "Jupiter": 10, "Venus": 12, "Saturn": 1}
    asc_sign = int(asc_lon // 30.0) % 12
    moon_sign = int(moon_lon // 30.0) % 12
    ninth_from_lagna_lord = SIGN_LORDS[(asc_sign + 8) % 12]
    ninth_from_moon_lord = SIGN_LORDS[(moon_sign + 8) % 12]
    indu_sum = (kalas[ninth_from_lagna_lord] + kalas[ninth_from_moon_lord]) % 12
    if indu_sum == 0:
        indu_sum = 12
    indu_sign = (moon_sign + indu_sum - 1) % 12
    indu_lagna = norm360(indu_sign * 30.0 + (moon_lon % 30.0))

    # Pranapada Lagna (BPHS): Vighatis from sunrise / 15 -> add to Sun (varies by Sun sign modality)
    vighatis = elapsed_hours * 150.0  # 1 hour = 2.5 ghatis = 150 vighatis
    sun_sr_sign = int(sun_at_sr // 30.0) % 12
    modality_offset = {0: 0.0, 1: 240.0, 2: 120.0}[sun_sr_sign % 3]  # Movable=0, Fixed=9th(+240), Dual=5th(+120)
    pranapada = norm360(sun_at_sr + modality_offset + (vighatis / 15.0) * 30.0)

    # Varnada Lagna (simplified classical odd/even count from Aries/Pisces)
    def _varnada_count(sign_idx: int) -> int:
        # 1-indexed sign number: odd signs count from Aries (1..12), even count from Pisces (12..1)
        if sign_idx % 2 == 0:  # Odd sign (Aries=0)
            return sign_idx + 1
        return 12 - sign_idx

    hl_sign = int(hora_lagna // 30.0) % 12
    c1 = _varnada_count(asc_sign)
    c2 = _varnada_count(hl_sign)
    if (asc_sign % 2) == (hl_sign % 2):
        vc = c1 + c2
    else:
        vc = abs(c1 - c2)
    vc = ((vc - 1) % 12) + 1
    varnada_sign = (vc - 1) if (asc_sign % 2 == 0) else (12 - vc) % 12
    varnada_lagna = norm360(varnada_sign * 30.0 + (asc_lon % 30.0))

    return {
        "upagrahas": {k: {"name": k, **lon_to_sign_info(v)} for k, v in upagraha_lons.items()},
        "special_lagnas": {
            "Bhava Lagna": lon_to_sign_info(bhava_lagna),
            "Hora Lagna": lon_to_sign_info(hora_lagna),
            "Ghati Lagna": lon_to_sign_info(ghati_lagna),
            "Sree Lagna": lon_to_sign_info(sree_lagna),
            "Indu Lagna": lon_to_sign_info(indu_lagna),
            "Pranapada Lagna": lon_to_sign_info(pranapada),
            "Varnada Lagna": lon_to_sign_info(varnada_lagna),
        },
    }
