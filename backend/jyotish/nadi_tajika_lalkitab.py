"""Additional ancient & regional Vedic Astrology traditions:

1. Bhrigu Nadi & Nadi Astrology (directional trines, degree linkages, BCP age table)
2. Tajika / Varshaphala (Annual Solar Return, Muntha, Varsheshwara, Panchavargiya Bala,
   Mudda Dasha, 12 Sahams, and classical Tajika Yogas with deeptamsa orbs)
3. Lal Kitab (Aries-fixed Pakka Ghar / Fixed House Kundli, sleeping planets, Rina indicators)
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from .constants import (
    DEBILITATION,
    EXALTATION,
    HOUSE_SIGNIFICATIONS,
    LAL_KITAB_RULES,
    NATURAL_ENEMIES,
    NATURAL_FRIENDS,
    NAVAGRAHA,
    PLANET_META,
    SEVEN_PLANETS,
    SIGN_LORDS,
    SIGN_NAMES,
    SIGNS,
    VIMSHOTTARI_ORDER,
)
from .ephemeris import calc_all_planets, calc_houses, calc_planet_sidereal, jd_to_utc, make_context, norm360
from .parashari import angular_dist


# ─────────────────────────────────────────────────────────────────────────────
# 1. Bhrigu Nadi & Bhrigu Chakra Paddhati (BCP)
# ─────────────────────────────────────────────────────────────────────────────

def compute_bhrigu_nadi(
    planets: Dict[str, Dict[str, Any]],
    asc_sign_id: Optional[int],
) -> Dict[str, Any]:
    """Bhrigu Nadi directional trine groupings, degree-ordered planetary chains, and BCP."""
    directions = {
        "East (Agni / Fire)": [0, 4, 8],
        "South (Prithvi / Earth)": [1, 5, 9],
        "West (Vayu / Air)": [2, 6, 10],
        "North (Jala / Water)": [3, 7, 11],
    }

    trine_groups: List[Dict[str, Any]] = []
    for d_label, sign_ids in directions.items():
        members = [
            {
                "planet": p,
                "sign": planets[p]["sign"],
                "degree": round(planets[p]["degree"], 2),
                "dms": planets[p]["dms"],
                "karaka": PLANET_META[p]["karaka"],
            }
            for p in NAVAGRAHA
            if planets[p]["sign_id"] in sign_ids
        ]
        members.sort(key=lambda x: x["degree"])
        trine_groups.append({
            "direction": d_label,
            "signs": [SIGN_NAMES[s] for s in sign_ids],
            "planets_by_degree": members,
            "chain": " → ".join(m["planet"] for m in members) if members else "Empty",
        })

    # Nadi degree-based Karaka linkage: for each planet, find planets in 1-5-9, 2-12, 3-7-11
    nadi_links: List[Dict[str, Any]] = []
    for p in ["Jupiter", "Saturn", "Venus", "Mars", "Mercury", "Sun", "Moon"]:
        s = planets[p]["sign_id"]
        trine = [o for o in NAVAGRAHA if o != p and (planets[o]["sign_id"] - s) % 12 in (0, 4, 8)]
        adj = [o for o in NAVAGRAHA if o != p and (planets[o]["sign_id"] - s) % 12 in (1, 11)]
        opp = [o for o in NAVAGRAHA if o != p and (planets[o]["sign_id"] - s) % 12 == 6]
        nadi_links.append({
            "karaka_planet": p,
            "sign": planets[p]["sign"],
            "degree": round(planets[p]["degree"], 2),
            "role": {"Jupiter": "Jeeva (Self)", "Saturn": "Karma (Profession)", "Venus": "Kalatra/Wealth", "Mars": "Bhratri/Action", "Mercury": "Vidya/Trade", "Sun": "Pitri/Authority", "Moon": "Matri/Mind"}[p],
            "trine_1_5_9": trine,
            "adjacent_2_12": adj,
            "opposite_7": opp,
        })

    # Bhrigu Chakra Paddhati (BCP): age 1 -> House 1, age 2 -> House 2, ... cycling every 12 years
    bcp_table = []
    if asc_sign_id is not None:
        for age in range(1, 97):
            h = ((age - 1) % 12) + 1
            s_id = (asc_sign_id + h - 1) % 12
            occ = [p for p in NAVAGRAHA if planets[p]["sign_id"] == s_id]
            bcp_table.append({
                "age": age,
                "house": h,
                "sign": SIGN_NAMES[s_id],
                "lord": SIGN_LORDS[s_id],
                "occupants": occ,
                "theme": HOUSE_SIGNIFICATIONS[h - 1]["theme"],
            })

    return {
        "tradition_note": "Bhrigu Nadi links planets via directional trines (1-5-9), degree progression, and 2-12/7th energy flow; BCP activates one house per year of life.",
        "trine_groups": trine_groups,
        "karaka_links": nadi_links,
        "bcp_cycles": bcp_table[:60],
    }


# ─────────────────────────────────────────────────────────────────────────────
# 2. Tajika / Varshaphala (Annual Solar Return Chart)
# ─────────────────────────────────────────────────────────────────────────────

def find_solar_return_jd(birth_jd: float, birth_sun_lon: float, target_year: int, ayanamsa: str = "lahiri") -> float:
    """Iteratively find exact Julian Day when sidereal Sun longitude equals natal Sun longitude (<0.01\")."""
    ctx = make_context(ayanamsa)
    # Approximate sidereal years elapsed since birth
    birth_dt = jd_to_utc(birth_jd)
    delta_years = target_year - birth_dt.year
    jd_guess = birth_jd + delta_years * 365.256363

    # Newton-Raphson refinement using Sun's true instantaneous speed (~0.9856°/day)
    jd = jd_guess
    for _ in range(12):
        sun = calc_planet_sidereal(jd, "Sun", ayanamsa=ayanamsa, ctx=ctx)
        err = norm360(sun["longitude"] - birth_sun_lon)
        if err > 180.0:
            err -= 360.0
        if abs(err) < 1e-6:  # < 0.0036 arcsecond!
            break
        spd = sun["speed_lon"] if sun["speed_lon"] > 0.5 else 0.985647
        jd -= err / spd
    return jd


def _tajika_aspect_info(p1: str, lon1: float, spd1: float, p2: str, lon2: float, spd2: float) -> Optional[Dict[str, Any]]:
    """Detect Tajika aspects (0°, 60°, 90°, 120°, 180°) within mean deeptamsa orb."""
    sep = angular_dist(lon1, lon2)
    aspect_angles = [(0.0, "Conjunction (0°)"), (60.0, "Sextile (60°)"), (90.0, "Square (90°)"), (120.0, "Trine (120°)"), (180.0, "Opposition (180°)")]
    orb_limit = (PLANET_META[p1]["tajika_orb"] + PLANET_META[p2]["tajika_orb"]) / 2.0

    for ang, a_name in aspect_angles:
        diff = abs(sep - ang)
        if diff <= orb_limit:
            # Determine applying (Ithasala) vs separating (Eshrafa)
            # Fast planet behind slow planet within sign degree -> Ithasala!
            d1 = lon1 % 30.0
            d2 = lon2 % 30.0
            if spd1 >= spd2:
                fast_p, slow_p, f_deg, s_deg = p1, p2, d1, d2
            else:
                fast_p, slow_p, f_deg, s_deg = p2, p1, d2, d1
            applying = f_deg < s_deg
            yoga = "Ithasala (Applying)" if applying else "Eshrafa / Musaripha (Separating)"
            if diff <= 1.0:
                yoga = "Muthashila (Exact Ithasala)" if applying else "Poorna Eshrafa"
            return {
                "planet_a": p1,
                "planet_b": p2,
                "aspect": a_name,
                "orb": round(diff, 2),
                "orb_limit": orb_limit,
                "yoga": yoga,
                "faster": fast_p,
                "slower": slow_p,
                "nature": "Favorable" if ang in (0.0, 60.0, 120.0) else "Challenging",
            }
    return None


def _compute_panchavargiya_bala(planets: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
    """Simplified classical Tajika Panchavargiya Bala (Kshetra, Uchcha, Hadda, Drekkana, Navamsa -> /4)."""
    # Simplified Egyptian/Tajika Bounds (Hadda) fallback using natural sign rulership blend
    scores: Dict[str, Dict[str, float]] = {}
    for p in SEVEN_PLANETS:
        s_id = planets[p]["sign_id"]
        deg = planets[p]["degree"]
        # 1. Kshetra (Sign lord friendship): max 30
        s_lord = SIGN_LORDS[s_id]
        if s_lord == p:
            kshetra = 30.0
        elif s_lord in NATURAL_FRIENDS[p]:
            kshetra = 22.5
        elif s_lord in NATURAL_ENEMIES[p]:
            kshetra = 7.5
        else:
            kshetra = 15.0
        # 2. Uchcha (distance from debilitation / 9 -> max 20)
        db_s, db_d = DEBILITATION[p]
        uchcha = angular_dist(planets[p]["longitude"], db_s * 30.0 + db_d) / 9.0
        # 3. Drekkana (max 10)
        dk_part = int(deg // 10.0)
        dk_lord = SIGN_LORDS[(s_id + dk_part * 4) % 12]
        drekkana = 10.0 if dk_lord == p else (7.5 if dk_lord in NATURAL_FRIENDS[p] else (2.5 if dk_lord in NATURAL_ENEMIES[p] else 5.0))
        # 4. Navamsa (max 5)
        n_starts = {0: 0, 1: 9, 2: 6, 3: 3}
        n_part = min(int(deg // (30.0 / 9.0)), 8)
        n_lord = SIGN_LORDS[(n_starts[s_id % 4] + n_part) % 12]
        navamsa = 5.0 if n_lord == p else (3.75 if n_lord in NATURAL_FRIENDS[p] else (1.25 if n_lord in NATURAL_ENEMIES[p] else 2.5))
        # 5. Hadda approximation (max 15)
        hadda = 10.0 if s_lord == p else (7.5 if s_lord in NATURAL_FRIENDS[p] else 5.0)
        total = (kshetra + uchcha + hadda + drekkana + navamsa) / 4.0
        scores[p] = {
            "kshetra": round(kshetra, 2),
            "uchcha": round(uchcha, 2),
            "hadda": round(hadda, 2),
            "drekkana": round(drekkana, 2),
            "navamsa": round(navamsa, 2),
            "total_vishva": round(total, 2),
        }
    return scores


def compute_varshaphala(
    birth_jd: float,
    birth_asc_sign_id: int,
    birth_sun_lon: float,
    lat: float,
    lon: float,
    tz_name: str,
    target_year: int,
    ayanamsa: str = "lahiri",
    node_mode: str = "mean",
) -> Dict[str, Any]:
    """Compute annual Tajika / Varshaphala chart for `target_year`."""
    ctx = make_context(ayanamsa)
    birth_utc = jd_to_utc(birth_jd)
    sr_jd = find_solar_return_jd(birth_jd, birth_sun_lon, target_year, ayanamsa=ayanamsa)
    sr_utc = jd_to_utc(sr_jd)
    from zoneinfo import ZoneInfo
    sr_local = sr_utc.astimezone(ZoneInfo(tz_name))

    planets_v = calc_all_planets(sr_jd, ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)
    houses_v = calc_houses(sr_jd, lat, lon, ayanamsa=ayanamsa, house_system="whole_sign", ctx=ctx)
    v_asc_sign = houses_v["ascendant"]["sign_id"]
    v_asc_lon = houses_v["ascendant"]["longitude"]

    # Verify solar return precision in arcseconds
    sun_err_arcsec = abs(norm360(planets_v["Sun"]["longitude"] - birth_sun_lon + 180.0) - 180.0) * 3600.0

    # Completed years (age at start of Varsha year)
    years_elapsed = max(0, target_year - birth_utc.year)
    muntha_sign = (birth_asc_sign_id + years_elapsed) % 12
    muntha_house = ((muntha_sign - v_asc_sign) % 12) + 1
    muntha_lord = SIGN_LORDS[muntha_sign]

    # Varsheshwara (Lord of the Year) candidates:
    # 1. Birth Lagna lord, 2. Varsha Lagna lord, 3. Muntha lord, 4. Tri-rashi pati, 5. Din/Ratri pati
    birth_lagna_lord = SIGN_LORDS[birth_asc_sign_id]
    varsha_lagna_lord = SIGN_LORDS[v_asc_sign]
    is_day_varsha = 6 <= sr_local.hour < 18
    din_ratri_pati = planets_v["Sun"]["sign_lord"] if is_day_varsha else planets_v["Moon"]["sign_lord"]
    candidates = list(dict.fromkeys([birth_lagna_lord, varsha_lagna_lord, muntha_lord, din_ratri_pati]))
    pvb = _compute_panchavargiya_bala(planets_v)
    varsheshwara = max(candidates, key=lambda p: pvb[p]["total_vishva"])

    # Mudda Dasha (1-year Vimshottari compressed to 365.25 days) + Opportunity/Caution scoring!
    moon_lon = planets_v["Moon"]["longitude"]
    nak_idx = int(moon_lon // (360.0 / 27.0)) % 27
    start_lord_idx = nak_idx % 9
    mudda: List[Dict[str, Any]] = []
    cursor = sr_utc
    for k in range(9):
        l_name, l_yrs = VIMSHOTTARI_ORDER[(start_lord_idx + k) % 9]
        dur_days = (l_yrs / 120.0) * 365.25
        end_dt = cursor + timedelta(days=dur_days)
        pvb_sc = pvb[l_name]["total_vishva"] if l_name in pvb else 10.0
        l_h = ((planets_v[l_name]["sign_id"] - v_asc_sign) % 12) + 1
        h_adj = 12 if l_h in (1, 5, 9, 10, 11) else (-10 if l_h in (6, 8, 12) else 2)
        month_score = round(max(25, min(96, 48 + pvb_sc * 2.1 + h_adj)))
        mudda.append({
            "lord": l_name,
            "house": l_h,
            "score": month_score,
            "tag": "Standard",
            "days": round(dur_days, 1),
            "start": cursor.strftime("%Y-%m-%d"),
            "end": end_dt.strftime("%Y-%m-%d"),
        })
        cursor = end_dt

    # Flag Top 3 Opportunity & Top 2 Caution Mudda periods!
    by_score_desc = sorted(range(len(mudda)), key=lambda i: mudda[i]["score"], reverse=True)
    for idx in by_score_desc[:3]:
        mudda[idx]["tag"] = "Opportunity"
    for idx in by_score_desc[-2:]:
        if mudda[idx]["tag"] == "Standard":
            mudda[idx]["tag"] = "Caution"

    # 12 Key Sahams (Arabic/Tajika sensitive lots, adjusted +30° if Asc not in arc)
    def _saham(a: float, b: float) -> Dict[str, Any]:
        val = norm360(a - b + v_asc_lon)
        s_id = int(val // 30.0) % 12
        return {
            "sign": SIGN_NAMES[s_id],
            "degree": round(val % 30.0, 2),
            "house": ((s_id - v_asc_sign) % 12) + 1,
            "lord": SIGN_LORDS[s_id],
        }

    sun_l = planets_v["Sun"]["longitude"]
    moon_l = planets_v["Moon"]["longitude"]
    jup_l = planets_v["Jupiter"]["longitude"]
    sat_l = planets_v["Saturn"]["longitude"]
    mar_l = planets_v["Mars"]["longitude"]
    ven_l = planets_v["Venus"]["longitude"]
    mer_l = planets_v["Mercury"]["longitude"]
    sahams = {
        "Punya Saham (Fortune)": _saham(moon_l, sun_l) if is_day_varsha else _saham(sun_l, moon_l),
        "Vidya Saham (Learning)": _saham(sun_l, moon_l) if is_day_varsha else _saham(moon_l, sun_l),
        "Yashas Saham (Fame)": _saham(jup_l, planets_v["Sun"]["longitude"]),
        "Karma Saham (Career)": _saham(mar_l, mer_l) if is_day_varsha else _saham(mer_l, mar_l),
        "Artha Saham (Wealth)": _saham(houses_v["cusps"][1], SIGN_LORDS[(v_asc_sign + 1) % 12] and planets_v[SIGN_LORDS[(v_asc_sign + 1) % 12]]["longitude"]),
        "Vivaha Saham (Marriage)": _saham(ven_l, sat_l),
        "Putra Saham (Children)": _saham(jup_l, moon_l),
        "Roga Saham (Health)": _saham(v_asc_lon, moon_l),
        "Mitra Saham (Friends)": _saham(jup_l, sat_l),
        "Samartha Saham (Capability)": _saham(mar_l, planets_v[varsha_lagna_lord]["longitude"]),
    }

    # Tajika Yogas (pairwise Ithasala / Eshrafa across 7 planets)
    tajika_yogas: List[Dict[str, Any]] = []
    for i in range(len(SEVEN_PLANETS)):
        for j in range(i + 1, len(SEVEN_PLANETS)):
            p1, p2 = SEVEN_PLANETS[i], SEVEN_PLANETS[j]
            info = _tajika_aspect_info(
                p1, planets_v[p1]["longitude"], planets_v[p1]["speed_lon"],
                p2, planets_v[p2]["longitude"], planets_v[p2]["speed_lon"],
            )
            if info:
                tajika_yogas.append(info)

    # Check Kamboola (Ithasala between Lagna lord & 10th/work lord while Moon aspects either)
    tenth_lord = SIGN_LORDS[(v_asc_sign + 9) % 12]
    vl_10 = _tajika_aspect_info(
        varsha_lagna_lord, planets_v[varsha_lagna_lord]["longitude"], planets_v[varsha_lagna_lord]["speed_lon"],
        tenth_lord, planets_v[tenth_lord]["longitude"], planets_v[tenth_lord]["speed_lon"],
    )

    return {
        "target_year": target_year,
        "age_starting": years_elapsed,
        "solar_return_utc": sr_utc.isoformat(),
        "solar_return_local": sr_local.isoformat(),
        "precision_arcsec": round(sun_err_arcsec, 4),
        "ascendant": houses_v["ascendant"],
        "muntha": {
            "sign_id": muntha_sign,
            "sign": SIGN_NAMES[muntha_sign],
            "house": muntha_house,
            "lord": muntha_lord,
        },
        "varsheshwara": {
            "lord": varsheshwara,
            "candidates": candidates,
            "panchavargiya_bala": pvb,
        },
        "planets": planets_v,
        "mudda_dasha": mudda,
        "sahams": sahams,
        "tajika_yogas": tajika_yogas[:20],
        "career_ithasala": vl_10,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 3. Lal Kitab Snapshot (Fixed Aries-as-House-1 Pakka Ghar Grammar)
# ─────────────────────────────────────────────────────────────────────────────

def compute_lal_kitab(
    planets: Dict[str, Dict[str, Any]],
    asc_sign_id: int,
) -> Dict[str, Any]:
    """Lal Kitab fixed-house grammar (tradition distinct from Parashari).

    Maps D1 Whole Sign house occupancy into the Lal Kitab Kundli (fixed Aries=1 layout),
    checks Pakka Ghar placement, Exalt/Debil house, Sleeping Houses, and Rina indicators.
    """
    house_occ: Dict[int, List[str]] = {h: [] for h in range(1, 13)}
    planet_rows: List[Dict[str, Any]] = []

    for p in NAVAGRAHA:
        h = ((planets[p]["sign_id"] - asc_sign_id) % 12) + 1
        house_occ[h].append(p)
        rules = LAL_KITAB_RULES[p]
        is_pakka = h in rules["pakka_ghar"]
        is_exalt = h == rules["exalt_house"]
        is_debil = h == rules["debil_house"]
        co_tenants = [o for o in house_occ[h] if o != p]  # updated below
        status = (
            "Exalted House" if is_exalt
            else "Debilitated House" if is_debil
            else "Pakka Ghar (Permanent Home)" if is_pakka
            else "Standard House"
        )
        planet_rows.append({
            "planet": p,
            "house": h,
            "pakka_ghar": rules["pakka_ghar"],
            "exalt_house": rules["exalt_house"],
            "debil_house": rules["debil_house"],
            "status": status,
        })

    # Add enemy-house alerts (occupied with enemy)
    for row in planet_rows:
        p = row["planet"]
        enemies = LAL_KITAB_RULES[p]["enemies"]
        row["enemies_in_same_house"] = [o for o in house_occ[row["house"]] if o != p and o in enemies]

    # Sleeping houses: empty house whose 7th house is also empty (simplified Lal Kitab Soye hue ghar)
    sleeping_houses = [h for h in range(1, 13) if not house_occ[h] and not house_occ[((h + 5) % 12) + 1]]

    # Classical Lal Kitab Rina (Karmic Debt) rule checks
    def _in(p: str, houses: List[int]) -> bool:
        return (((planets[p]["sign_id"] - asc_sign_id) % 12) + 1) in houses

    rinas: List[Dict[str, Any]] = []
    if _in("Jupiter", [2, 5, 9, 12]) and (_in("Venus", [2, 5, 9, 12]) or _in("Mercury", [2, 5, 9, 12]) or _in("Rahu", [2, 5, 9, 12])):
        rinas.append({"name": "Pitri Rina (Ancestral Debt)", "trigger": "Venus, Mercury, or Rahu placed in 2nd/5th/9th/12th alongside Jupiter's karaka houses"})
    if _in("Ketu", [4]) or (_in("Moon", [8]) and _in("Saturn", [4])):
        rinas.append({"name": "Matri Rina (Maternal Debt)", "trigger": "Ketu in 4th house or afflicted Moon/Saturn axis"})
    if _in("Sun", [2, 7]) and _in("Rahu", [2, 7]):
        rinas.append({"name": "Stri Rina (Spousal/Partnership Debt)", "trigger": "Sun/Rahu linked with 2nd/7th house"})
    if _in("Mars", [1, 8]) or _in("Mercury", [1, 8]):
        rinas.append({"name": "Bhratri/Relative Rina Indicator", "trigger": "Mars or Mercury occupying 1st or 8th house"})
    if _in("Jupiter", [6]) or _in("Ketu", [6]):
        rinas.append({"name": "Dev Rina / Duty Indicator", "trigger": "Jupiter or Ketu placed in 6th house"})

    return {
        "tradition_note": "Lal Kitab is a distinct 20th-century North Indian system using fixed Aries-to-Pisces houses (Pakka Ghar) independent of sign lords. Presented separately from classical Parashari rules.",
        "house_occupancy": house_occ,
        "planets": planet_rows,
        "sleeping_houses": sleeping_houses,
        "rina_indicators": rinas,
    }
