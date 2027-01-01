"""Krishnamurti Paddhati (KP / Stellar Astrology) module.

Computes exact 249-sub proportional Vimshottari Star Lord, Sub Lord, and Sub-Sub Lord
for every planet and all 12 Placidus house cusps (computed under KP ayanamsa),
4-level KP Significators (planets & houses), and Ruling Planets (RP).
"""

from __future__ import annotations

from typing import Any, Dict, List

from .constants import NAKSHATRA_SPAN, NAKSHATRAS, SIGN_LORDS, SIGN_NAMES, VIMSHOTTARI_ORDER
from .ephemeris import calc_all_planets, calc_houses, make_context, norm360


def kp_lords(lon: float) -> Dict[str, Any]:
    """Exact KP Sign Lord, Star (Nakshatra) Lord, Sub Lord, and Sub-Sub Lord for a sidereal longitude."""
    lon = norm360(lon)
    sign_id = int(lon // 30.0) % 12
    sign_lord = SIGN_LORDS[sign_id]

    nak_id = int(lon // NAKSHATRA_SPAN) % 27
    star_lord = NAKSHATRAS[nak_id]["lord"]
    pos_in_nak = lon - nak_id * NAKSHATRA_SPAN

    # Sub-lords start from the star lord in Vimshottari sequence, proportional to years/120
    start_idx = next(i for i, (l, _) in enumerate(VIMSHOTTARI_ORDER) if l == star_lord)
    sub_lord = star_lord
    sub_start = 0.0
    sub_span = NAKSHATRA_SPAN
    cursor = 0.0
    for k in range(9):
        l_name, l_yrs = VIMSHOTTARI_ORDER[(start_idx + k) % 9]
        span = NAKSHATRA_SPAN * (l_yrs / 120.0)
        if cursor + span >= pos_in_nak - 1e-12 or k == 8:
            sub_lord = l_name
            sub_start = cursor
            sub_span = span
            break
        cursor += span

    # Sub-Sub lord inside sub span
    pos_in_sub = max(0.0, pos_in_nak - sub_start)
    ss_start_idx = next(i for i, (l, _) in enumerate(VIMSHOTTARI_ORDER) if l == sub_lord)
    sub_sub_lord = sub_lord
    cursor2 = 0.0
    for k in range(9):
        l_name, l_yrs = VIMSHOTTARI_ORDER[(ss_start_idx + k) % 9]
        span2 = sub_span * (l_yrs / 120.0)
        if cursor2 + span2 >= pos_in_sub - 1e-12 or k == 8:
            sub_sub_lord = l_name
            break
        cursor2 += span2

    return {
        "longitude": round(lon, 6),
        "sign": SIGN_NAMES[sign_id],
        "sign_lord": sign_lord,
        "nakshatra": NAKSHATRAS[nak_id]["name"],
        "star_lord": star_lord,
        "sub_lord": sub_lord,
        "sub_sub_lord": sub_sub_lord,
    }


def _house_of_lon(lon: float, cusps: List[float]) -> int:
    """Return 1-indexed Placidus house containing sidereal longitude `lon`."""
    lon = norm360(lon)
    for i in range(12):
        s = cusps[i]
        e = cusps[(i + 1) % 12]
        if s < e:
            if s <= lon < e:
                return i + 1
        else:
            if lon >= s or lon < e:
                return i + 1
    return 1


def compute_kp_chart(
    jd_ut: float,
    lat: float,
    lon: float,
    weekday_lord: str,
    node_mode: str = "mean",
) -> Dict[str, Any]:
    """Compute complete KP system chart ALWAYS anchored to KP Ayanamsa & Placidus cusps."""
    ctx_kp = make_context("kp")
    planets_kp = calc_all_planets(jd_ut, ayanamsa="kp", node_mode=node_mode, ctx=ctx_kp)
    houses_kp = calc_houses(jd_ut, lat, lon, ayanamsa="kp", house_system="placidus", ctx=ctx_kp)
    cusps = houses_kp["placidus_cusps"]

    cusp_table: List[Dict[str, Any]] = []
    for i in range(12):
        c_info = kp_lords(cusps[i])
        cusp_table.append({
            "cusp": i + 1,
            "degree_in_sign": round(cusps[i] % 30.0, 4),
            **c_info,
        })

    planet_table: Dict[str, Dict[str, Any]] = {}
    occupants_by_house: Dict[int, List[str]] = {h: [] for h in range(1, 13)}
    owned_by_planet: Dict[str, List[int]] = {p: [] for p in planets_kp}

    for c in cusp_table:
        if c["sign_lord"] in owned_by_planet:
            owned_by_planet[c["sign_lord"]].append(c["cusp"])

    for p_name, pd in planets_kp.items():
        h = _house_of_lon(pd["longitude"], cusps)
        occupants_by_house[h].append(p_name)
        lords = kp_lords(pd["longitude"])
        planet_table[p_name] = {
            "planet": p_name,
            "house": h,
            "degree_in_sign": round(pd["degree"], 4),
            "is_retrograde": pd["is_retrograde"],
            **lords,
        }

    # 4-Level KP House Significators (classical descending strength):
    # A: Planets in the star of occupants of house H
    # B: Planets occupying house H
    # C: Planets in the star of the owner of house H
    # D: Owner of house H
    house_significators: List[Dict[str, Any]] = []
    planet_signifies: Dict[str, set[int]] = {p: set() for p in planets_kp}

    for h in range(1, 13):
        occs = occupants_by_house[h]
        owner = cusp_table[h - 1]["sign_lord"]
        lvl_a = sorted({p for p, pd in planet_table.items() if pd["star_lord"] in occs})
        lvl_b = sorted(occs)
        lvl_c = sorted({p for p, pd in planet_table.items() if pd["star_lord"] == owner})
        lvl_d = [owner]
        all_sigs = sorted(set(lvl_a) | set(lvl_b) | set(lvl_c) | set(lvl_d))
        for p in all_sigs:
            planet_signifies[p].add(h)
        house_significators.append({
            "house": h,
            "level_a_star_of_occupant": lvl_a,
            "level_b_occupant": lvl_b,
            "level_c_star_of_owner": lvl_c,
            "level_d_owner": lvl_d,
            "all": all_sigs,
        })

    # Attach signified houses & own-house/star-house details to planets
    planet_significators: List[Dict[str, Any]] = []
    for p_name, pd in planet_table.items():
        sl = pd["star_lord"]
        sl_occ = planet_table[sl]["house"] if sl in planet_table else None
        sl_own = owned_by_planet.get(sl, [])
        planet_significators.append({
            "planet": p_name,
            "occupied_house": pd["house"],
            "owned_houses": owned_by_planet[p_name],
            "star_lord": sl,
            "star_lord_occupied": sl_occ,
            "star_lord_owned": sl_own,
            "sub_lord": pd["sub_lord"],
            "combined_significations": sorted(planet_signifies[p_name]),
        })

    # Ruling Planets (RP) for the chart moment
    asc_kp = cusp_table[0]
    moon_kp = planet_table["Moon"]
    ruling_planets = {
        "day_lord": weekday_lord,
        "lagna_sign_lord": asc_kp["sign_lord"],
        "lagna_star_lord": asc_kp["star_lord"],
        "lagna_sub_lord": asc_kp["sub_lord"],
        "moon_sign_lord": moon_kp["sign_lord"],
        "moon_star_lord": moon_kp["star_lord"],
        "moon_sub_lord": moon_kp["sub_lord"],
    }

    return {
        "ayanamsa_used": "KP (Krishnamurti) + Placidus Cusps",
        "cusps": cusp_table,
        "planets": list(planet_table.values()),
        "house_significators": house_significators,
        "planet_significators": planet_significators,
        "ruling_planets": ruling_planets,
        "warnings": houses_kp["warnings"],
    }
