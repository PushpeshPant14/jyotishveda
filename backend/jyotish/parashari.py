"""Classical Parashari Jyotish (BPHS) analytical core.

Computes:
- Dignities, Combustion, Planetary War (Graha Yuddha), Retrograde status
- Naisargika, Tatkalika, and Panchadha (5-fold compound) Maitri
- Graha Drishti (classical special aspects & Virupa aspect strengths)
- Avasthas (Baladi, Jagradadi, Deeptadi)
- Full Shadbala (Sthana, Dig, Kala, Chesta, Naisargika, Drik) + Ishta/Kashta Phala
- Bhavabala (all 12 houses)
- Complete Ashtakavarga (BAV for 7 planets + Lagna, SAV = 337 invariant,
  Trikona Shodhana, Ekadhipatya Shodhana, Shodhya Pinda)
- Sripati Bhava Chalit shifts vs D1 Whole Sign
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from .constants import (
    DEBILITATION,
    EXALTATION,
    MOOLATRIKONA,
    NATURAL_ENEMIES,
    NATURAL_FRIENDS,
    NAVAGRAHA,
    PLANET_META,
    PLANET_OWNED_SIGNS,
    SEVEN_PLANETS,
    SIGN_LORDS,
    SIGN_NAMES,
    SIGNS,
)
from .ephemeris import norm360

# BPHS Ch. 66-72 exact Ashtakavarga benefic house offsets (1-indexed from reference planet/lagna)
BAV_RULES: Dict[str, Dict[str, List[int]]] = {
    "Sun": {  # Total = 48
        "Sun": [1, 2, 4, 7, 8, 9, 10, 11],
        "Moon": [3, 6, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [5, 6, 9, 11],
        "Venus": [6, 7, 12],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11],
        "Ascendant": [3, 4, 6, 10, 11, 12],
    },
    "Moon": {  # Total = 49
        "Sun": [3, 6, 7, 8, 10, 11],
        "Moon": [1, 3, 6, 7, 10, 11],
        "Mars": [2, 3, 5, 6, 9, 10, 11],
        "Mercury": [1, 3, 4, 5, 7, 8, 10, 11],
        "Jupiter": [1, 4, 7, 8, 10, 11, 12],
        "Venus": [3, 4, 5, 7, 9, 10, 11],
        "Saturn": [3, 5, 6, 11],
        "Ascendant": [3, 6, 10, 11],
    },
    "Mars": {  # Total = 39
        "Sun": [3, 5, 6, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [3, 5, 6, 11],
        "Jupiter": [6, 10, 11, 12],
        "Venus": [6, 8, 11, 12],
        "Saturn": [1, 4, 7, 8, 9, 10, 11],
        "Ascendant": [1, 3, 6, 10, 11],
    },
    "Mercury": {  # Total = 54
        "Sun": [5, 6, 9, 11, 12],
        "Moon": [2, 4, 6, 8, 10, 11],
        "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
        "Mercury": [1, 3, 5, 6, 9, 10, 11, 12],
        "Jupiter": [6, 8, 11, 12],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 11],
        "Saturn": [1, 2, 4, 7, 8, 9, 10, 11],
        "Ascendant": [1, 2, 4, 6, 8, 10, 11],
    },
    "Jupiter": {  # Total = 56
        "Sun": [1, 2, 3, 4, 7, 8, 9, 10, 11],
        "Moon": [2, 5, 7, 9, 11],
        "Mars": [1, 2, 4, 7, 8, 10, 11],
        "Mercury": [1, 2, 4, 5, 6, 9, 10, 11],
        "Jupiter": [1, 2, 3, 4, 7, 8, 10, 11],
        "Venus": [2, 5, 6, 9, 10, 11],
        "Saturn": [3, 5, 6, 12],
        "Ascendant": [1, 2, 4, 5, 6, 7, 9, 10, 11],
    },
    "Venus": {  # Total = 52
        "Sun": [8, 11, 12],
        "Moon": [1, 2, 3, 4, 5, 8, 9, 11, 12],
        "Mars": [3, 5, 6, 9, 11, 12],
        "Mercury": [3, 5, 6, 9, 11],
        "Jupiter": [5, 8, 9, 10, 11],
        "Venus": [1, 2, 3, 4, 5, 8, 9, 10, 11],
        "Saturn": [3, 4, 5, 8, 9, 10, 11],
        "Ascendant": [1, 2, 3, 4, 5, 8, 9, 11],
    },
    "Saturn": {  # Total = 39
        "Sun": [1, 2, 4, 7, 8, 10, 11],
        "Moon": [3, 6, 11],
        "Mars": [3, 5, 6, 10, 11, 12],
        "Mercury": [6, 8, 9, 10, 11, 12],
        "Jupiter": [5, 6, 11, 12],
        "Venus": [6, 11, 12],
        "Saturn": [3, 5, 6, 11],
        "Ascendant": [1, 3, 4, 6, 10, 11],
    },
    "Ascendant": {  # Total = 49
        "Sun": [3, 4, 6, 10, 11, 12],
        "Moon": [3, 6, 10, 11, 12],
        "Mars": [1, 3, 6, 10, 11],
        "Mercury": [1, 2, 4, 6, 8, 10, 11],
        "Jupiter": [1, 2, 4, 5, 6, 7, 9, 10, 11],
        "Venus": [1, 2, 3, 4, 5, 8, 9],
        "Saturn": [1, 3, 4, 6, 10, 11],
        "Ascendant": [3, 6, 10, 11],
    },
}

# Rashi Gunakaras & Graha Gunakaras for Shodhya Pinda (BPHS)
RASHI_GUNAKARA = [7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12]
GRAHA_GUNAKARA = {"Sun": 5, "Moon": 5, "Mars": 8, "Mercury": 5, "Jupiter": 10, "Venus": 7, "Saturn": 5}

# Minimum required Shadbala (in Rupas, 1 Rupa = 60 Shashtiamsas/Virupas) per BPHS
SHADBALA_MIN_RUPAS = {
    "Sun": 6.5,
    "Moon": 6.0,
    "Mars": 5.0,
    "Mercury": 7.0,
    "Jupiter": 6.5,
    "Venus": 5.5,
    "Saturn": 5.0,
}

# Classical average daily mean motions (°/day) for Chesta Bala estimate
MEAN_SPEED = {
    "Mars": 0.5240,
    "Mercury": 1.3833,
    "Jupiter": 0.0831,
    "Venus": 1.2000,
    "Saturn": 0.0335,
}

# Classical Bhava Dig Bala category per house (1-indexed): Nara/Human, Jalachara/Water, Chatushpada/Quadruped, Keeta/Insect
def _sign_dig_category(sign_id: int) -> str:
    # Standard BPHS Bhava Dig Bala sign classification
    if sign_id in (2, 5, 6, 10):  # Ge, Vi, Li, Aq (also first half Sg)
        return "Nara"
    if sign_id in (0, 1, 4, 9):   # Ar, Ta, Le, Cp (also second half Sg)
        return "Chatushpada"
    if sign_id in (3, 11):        # Cn, Pi
        return "Jalachara"
    return "Keeta"                # Sc


def angular_dist(a: float, b: float) -> float:
    """Shortest angular separation between two ecliptic longitudes (0..180°)."""
    d = abs(norm360(a - b))
    return 360.0 - d if d > 180.0 else d


def compute_maitri(planets: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Compute Naisargika, Tatkalika (temporary), and Panchadha (5-fold) Maitri matrices."""
    natural: Dict[str, Dict[str, str]] = {}
    temporary: Dict[str, Dict[str, str]] = {}
    compound: Dict[str, Dict[str, str]] = {}

    for p1 in NAVAGRAHA:
        natural[p1] = {}
        temporary[p1] = {}
        compound[p1] = {}
        s1 = planets[p1]["sign_id"]
        for p2 in NAVAGRAHA:
            if p1 == p2:
                natural[p1][p2] = "Self"
                temporary[p1][p2] = "Self"
                compound[p1][p2] = "Self"
                continue
            if p2 in NATURAL_FRIENDS[p1]:
                n_rel, n_val = "Friend", 1
            elif p2 in NATURAL_ENEMIES[p1]:
                n_rel, n_val = "Enemy", -1
            else:
                n_rel, n_val = "Neutral", 0

            s2 = planets[p2]["sign_id"]
            house_diff = ((s2 - s1) % 12) + 1  # 1..12
            if house_diff in (2, 3, 4, 10, 11, 12):
                t_rel, t_val = "Friend", 1
            else:
                t_rel, t_val = "Enemy", -1

            tot = n_val + t_val
            if tot == 2:
                c_rel = "Great Friend"
            elif tot == 1:
                c_rel = "Friend"
            elif tot == 0:
                c_rel = "Neutral"
            elif tot == -1:
                c_rel = "Enemy"
            else:
                c_rel = "Great Enemy"

            natural[p1][p2] = n_rel
            temporary[p1][p2] = t_rel
            compound[p1][p2] = c_rel

    return {"natural": natural, "temporary": temporary, "compound": compound}


def compute_dignities_and_states(
    planets: Dict[str, Dict[str, Any]],
    maitri: Dict[str, Any],
) -> Dict[str, Dict[str, Any]]:
    """Compute dignity, combustion, planetary war (Graha Yuddha), and Baladi/Jagradadi/Deeptadi Avasthas."""
    sun_lon = planets["Sun"]["longitude"]
    states: Dict[str, Dict[str, Any]] = {}

    # Detect Graha Yuddha among Mars, Mercury, Jupiter, Venus, Saturn within 1°
    tara_grahas = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    war_map: Dict[str, List[Dict[str, Any]]] = {p: [] for p in NAVAGRAHA}
    for i in range(len(tara_grahas)):
        for j in range(i + 1, len(tara_grahas)):
            p1, p2 = tara_grahas[i], tara_grahas[j]
            sep = angular_dist(planets[p1]["longitude"], planets[p2]["longitude"])
            if sep <= 1.0:
                # Winner: higher northern latitude (classic Surya Siddhanta/BPHS convention)
                winner = p1 if planets[p1]["latitude"] >= planets[p2]["latitude"] else p2
                loser = p2 if winner == p1 else p1
                war_map[p1].append({"opponent": p2, "separation": round(sep, 3), "winner": winner})
                war_map[p2].append({"opponent": p1, "separation": round(sep, 3), "winner": winner})

    for p_name, p_data in planets.items():
        s_id = p_data["sign_id"]
        deg = p_data["degree"]
        lord = SIGN_LORDS[s_id]
        is_rx = p_data["is_retrograde"]

        # Exact compound dignity
        ex_s, ex_d = EXALTATION[p_name]
        db_s, _ = DEBILITATION[p_name]
        if s_id == ex_s:
            dignity = "Exalted"
            is_deep_exalt = abs(deg - ex_d) <= 1.0
        elif s_id == db_s:
            dignity = "Debilitated"
            is_deep_exalt = False
        elif p_name in MOOLATRIKONA and s_id == MOOLATRIKONA[p_name][0] and MOOLATRIKONA[p_name][1] <= deg < MOOLATRIKONA[p_name][2]:
            dignity = "Moolatrikona"
            is_deep_exalt = False
        elif s_id in PLANET_OWNED_SIGNS[p_name]:
            dignity = "Own Sign"
            is_deep_exalt = False
        else:
            rel = maitri["compound"][p_name][lord]
            dignity = f"{rel}'s Sign"
            is_deep_exalt = False

        # Combustion (Asta)
        orb = PLANET_META[p_name]["combust_orb_rx"] if is_rx else PLANET_META[p_name]["combust_orb"]
        sun_sep = angular_dist(p_data["longitude"], sun_lon) if p_name != "Sun" else 0.0
        is_combust = (p_name in ("Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")) and (sun_sep <= orb)
        is_cazimi = (p_name in ("Mercury", "Venus", "Mars", "Jupiter", "Saturn")) and (sun_sep <= 0.2833)

        # Baladi Avastha (odd vs even sign)
        is_odd = (s_id % 2 == 0)
        seg = min(int(deg // 6.0), 4)
        odd_labels = ["Bala (Infant)", "Kumara (Youth)", "Yuva (Adult)", "Vriddha (Old)", "Mrita (Dead)"]
        baladi = odd_labels[seg] if is_odd else odd_labels[4 - seg]

        # Jagradadi Avastha
        if dignity in ("Exalted", "Moolatrikona", "Own Sign"):
            jagradadi = "Jagrat (Awake)"
        elif "Friend" in dignity or "Neutral" in dignity:
            jagradadi = "Swapna (Dreaming)"
        else:
            jagradadi = "Sushupta (Sleeping)"

        # Deeptadi Avastha
        if dignity == "Exalted":
            deeptadi = "Deepta (Radiant)"
        elif dignity in ("Own Sign", "Moolatrikona"):
            deeptadi = "Swastha (Content)"
        elif dignity == "Debilitated":
            deeptadi = "Deena (Distressed)"
        elif is_combust:
            deeptadi = "Vikala (Agitated/Combust)"
        elif "Great Friend" in dignity or dignity == "Friend's Sign":
            deeptadi = "Mudita (Delighted)"
        elif "Enemy" in dignity:
            deeptadi = "Duhkhita (Troubled)"
        else:
            deeptadi = "Shanta (Peaceful)"

        states[p_name] = {
            "dignity": dignity,
            "is_deep_exalt": is_deep_exalt,
            "is_combust": is_combust,
            "is_cazimi": is_cazimi,
            "sun_separation_deg": round(sun_sep, 2),
            "combust_orb_deg": orb,
            "is_retrograde": is_rx,
            "planetary_war": war_map[p_name],
            "avasthas": {
                "baladi": baladi,
                "jagradadi": jagradadi,
                "deeptadi": deeptadi,
            },
        }
    return states


def drishti_virupa(planet: str, diff_deg: float) -> float:
    """Classical BPHS continuous Graha Drishti in Virupas (0..60) from aspecting planet
    to a point `diff_deg` (0..360) ahead along the zodiac.
    """
    d = norm360(diff_deg)
    # Standard base Drishti curve (BPHS Ch. 26)
    if 30.0 <= d < 60.0:
        base = (d - 30.0) / 2.0
    elif 60.0 <= d < 90.0:
        base = 15.0 + (d - 60.0)
    elif 90.0 <= d < 120.0:
        base = 45.0 - (d - 90.0) / 2.0
    elif 120.0 <= d < 150.0:
        base = 30.0 - (d - 120.0)
    elif 150.0 <= d < 180.0:
        base = (d - 150.0) * 2.0
    elif 180.0 <= d < 300.0:
        base = 60.0 - (d - 180.0) / 2.0
    else:
        base = 0.0

    # Special full aspects (Vishesha Drishti)
    if planet == "Mars":
        if 90.0 <= d < 120.0 or 210.0 <= d < 240.0:
            base = 60.0
    elif planet == "Jupiter":
        if 120.0 <= d < 150.0 or 240.0 <= d < 270.0:
            base = 60.0
    elif planet == "Saturn":
        if 60.0 <= d < 90.0 or 270.0 <= d < 300.0:
            base = 60.0
    return max(0.0, min(60.0, base))


def compute_graha_aspects(
    planets: Dict[str, Dict[str, Any]],
    include_node_aspects: bool = True,
) -> Dict[str, Any]:
    """Discrete sign/house aspects (7th for all, Mars 4/7/8, Jupiter 5/7/9, Saturn 3/7/10,
    optional Rahu/Ketu 5/7/9) plus continuous Virupa matrix.
    """
    special_houses = {
        "Sun": [7],
        "Moon": [7],
        "Mars": [4, 7, 8],
        "Mercury": [7],
        "Jupiter": [5, 7, 9],
        "Venus": [7],
        "Saturn": [3, 7, 10],
        "Rahu": [5, 7, 9] if include_node_aspects else [7],
        "Ketu": [5, 7, 9] if include_node_aspects else [7],
    }

    planet_aspects: Dict[str, List[Dict[str, Any]]] = {p: [] for p in NAVAGRAHA}
    aspected_by: Dict[str, List[str]] = {p: [] for p in NAVAGRAHA}
    virupa_matrix: Dict[str, Dict[str, float]] = {}

    for p1 in NAVAGRAHA:
        virupa_matrix[p1] = {}
        s1 = planets[p1]["sign_id"]
        l1 = planets[p1]["longitude"]
        for p2 in NAVAGRAHA:
            if p1 == p2:
                continue
            s2 = planets[p2]["sign_id"]
            l2 = planets[p2]["longitude"]
            h_diff = ((s2 - s1) % 12) + 1
            if p1 in SEVEN_PLANETS:
                virupa_matrix[p1][p2] = round(drishti_virupa(p1, norm360(l2 - l1)), 1)
            if h_diff in special_houses[p1]:
                planet_aspects[p1].append({
                    "target": p2,
                    "house_offset": h_diff,
                    "orb_deg": round(abs(angular_dist(l2, l1 + (h_diff - 1) * 30.0)), 2) if h_diff != 7 else round(abs(180.0 - angular_dist(l1, l2)), 2),
                })
                aspected_by[p2].append(p1)

    return {
        "outgoing": planet_aspects,
        "incoming": aspected_by,
        "virupa_matrix": virupa_matrix,
        "node_aspects_included": include_node_aspects,
    }


def assign_bhava_chalit(
    planets: Dict[str, Dict[str, Any]],
    sripati_bhavas: List[Dict[str, Any]],
    asc_sign_id: int,
) -> Dict[str, Dict[str, Any]]:
    """Determine each planet's Sripati Bhava Chalit house and flag any shift from D1 Whole Sign."""
    result: Dict[str, Dict[str, Any]] = {}
    for p_name, p_data in planets.items():
        lon = p_data["longitude"]
        d1_house = ((p_data["sign_id"] - asc_sign_id) % 12) + 1
        chalit_house = d1_house
        for b in sripati_bhavas:
            s = b["start"]
            e = b["end"]
            if s < e:
                if s <= lon < e:
                    chalit_house = b["house"]
                    break
            else:
                if lon >= s or lon < e:
                    chalit_house = b["house"]
                    break
        result[p_name] = {
            "d1_house": d1_house,
            "chalit_house": chalit_house,
            "shifted": chalit_house != d1_house,
        }
    return result


def compute_shadbala_and_bhavabala(
    planets: Dict[str, Dict[str, Any]],
    houses: Dict[str, Any],
    vargas_data: Dict[str, Any],
    maitri: Dict[str, Any],
    sun_times: Dict[str, Any],
    is_day: bool,
    weekday_idx: int,
    jd_ut: float,
) -> Dict[str, Any]:
    """Compute BPHS Six-Fold Shadbala (Sthana, Dig, Kala, Chesta, Naisargika, Drik),
    Ishta/Kashta Phala, and 12-house Bhavabala.
    """
    asc_lon = houses["ascendant"]["longitude"]
    asc_sign = houses["ascendant"]["sign_id"]
    mc_lon = houses["mc"]["longitude"]
    ic_lon = norm360(mc_lon + 180.0)
    dsc_lon = norm360(asc_lon + 180.0)

    sun_lon = planets["Sun"]["longitude"]
    moon_lon = planets["Moon"]["longitude"]
    paksha_deg = angular_dist(moon_lon, sun_lon)  # 0..180

    # Natural benefics / malefics for Drik Bala (Moon strong if waxing)
    moon_is_benefic = paksha_deg >= 60.0

    # Exact Saptavarga list for Saptavargaja Bala
    saptavargas = ["D1", "D2", "D3", "D7", "D9", "D12", "D30"]
    v_score_map = {"Exalted": 45.0, "Moolatrikona": 45.0, "Own": 30.0, "Friend": 22.5, "Neutral": 15.0, "Enemy": 7.5, "Debilitated": 3.75}
    d1_compound_map = {"Great Friend": 22.5, "Friend": 15.0, "Neutral": 7.5, "Enemy": 3.75, "Great Enemy": 1.875}

    # Kala Bala helpers: sunrise fraction (Nathonnatha)
    # Time from local midnight / noon approximation using sun_times
    sr_jd = sun_times["vedic_sunrise_jd"]
    ss_jd = sun_times["vedic_sunset_jd"]
    nsr_jd = sun_times["vedic_next_sunrise_jd"]
    noon_jd = (sr_jd + ss_jd) * 0.5
    midnight_jd = (ss_jd + nsr_jd) * 0.5
    # Distance from noon in hours (0..12)
    dist_noon_hrs = min(abs(jd_ut - noon_jd) * 24.0, 12.0)
    nathonnatha_day = max(0.0, (12.0 - dist_noon_hrs) * 5.0)  # 60 at noon, 0 at midnight

    # Tribhaga Bala: 3 equal parts of day or night
    if is_day:
        part = int(min(2, max(0, ((jd_ut - sr_jd) / max(1e-5, ss_jd - sr_jd)) * 3.0)))
        tribhaga_lord = ["Mercury", "Sun", "Saturn"][part]
    else:
        part = int(min(2, max(0, ((jd_ut - ss_jd) / max(1e-5, nsr_jd - ss_jd)) * 3.0)))
        tribhaga_lord = ["Moon", "Venus", "Mars"][part]

    day_lord = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"][weekday_idx]
    # Hora lord (Chaldean)
    from .constants import CHALDEAN_ORDER
    elapsed_hrs = (jd_ut - sr_jd) * 24.0
    if is_day:
        hora_idx = int(elapsed_hrs / max(0.1, (ss_jd - sr_jd) * 24.0 / 12.0))
    else:
        hora_idx = 12 + int(((jd_ut - ss_jd) * 24.0) / max(0.1, (nsr_jd - ss_jd) * 24.0 / 12.0))
    hora_lord = CHALDEAN_ORDER[(CHALDEAN_ORDER.index(day_lord) + max(0, hora_idx)) % 7]

    # Dig Bala zero-strength angles (opposite of strongest angle!)
    dig_power_point = {
        "Sun": mc_lon,
        "Mars": mc_lon,
        "Jupiter": asc_lon,
        "Mercury": asc_lon,
        "Moon": ic_lon,
        "Venus": ic_lon,
        "Saturn": dsc_lon,
    }

    shadbala: Dict[str, Dict[str, Any]] = {}
    for p in SEVEN_PLANETS:
        pl = planets[p]
        lon = pl["longitude"]
        s_id = pl["sign_id"]
        deg = pl["degree"]
        is_odd = (s_id % 2 == 0)

        # 1. Sthana Bala
        # 1a. Uchcha Bala: distance from debilitation / 3 (0..60)
        db_s, db_d = DEBILITATION[p]
        db_lon = db_s * 30.0 + db_d
        uchcha_bala = angular_dist(lon, db_lon) / 3.0

        # 1b. Saptavargaja Bala (sum over 7 vargas)
        saptavargaja = 0.0
        for vid in saptavargas:
            vd = vargas_data["vargas"][vid]["placements"][p]
            if vid == "D1":
                if vd["dignity"] in ("Exalted", "Moolatrikona"):
                    saptavargaja += 45.0
                elif vd["dignity"] == "Own":
                    saptavargaja += 30.0
                else:
                    lord = SIGN_LORDS[vd["sign_id"]]
                    saptavargaja += d1_compound_map.get(maitri["compound"][p][lord], 7.5)
            else:
                saptavargaja += v_score_map.get(vd["dignity"], 15.0)

        # 1c. Ojhayugmarasyamsa Bala (15 for Rashi + 15 for Navamsa)
        d9_sign = vargas_data["vargas"]["D9"]["placements"][p]["sign_id"]
        d9_odd = (d9_sign % 2 == 0)
        prefers_even = p in ("Moon", "Venus")
        ojha = (15.0 if (is_odd != prefers_even) else 0.0) + (15.0 if (d9_odd != prefers_even) else 0.0)

        # 1d. Kendradi Bala (from Lagna Whole Sign house)
        h_num = ((s_id - asc_sign) % 12) + 1
        if h_num in (1, 4, 7, 10):
            kendradi = 60.0
        elif h_num in (2, 5, 8, 11):
            kendradi = 30.0
        else:
            kendradi = 15.0

        # 1e. Drekkana Bala (15 virupas)
        decan = int(deg // 10.0)
        drekkana_b = 0.0
        if decan == 0 and p in ("Sun", "Mars", "Jupiter"):
            drekkana_b = 15.0
        elif decan == 1 and p in ("Mercury", "Saturn"):
            drekkana_b = 15.0
        elif decan == 2 and p in ("Moon", "Venus"):
            drekkana_b = 15.0

        sthana_bala = uchcha_bala + saptavargaja + ojha + kendradi + drekkana_b

        # 2. Dig Bala: 60 when at strongest angle, 0 at opposite angle
        dig_zero = norm360(dig_power_point[p] + 180.0)
        dig_bala = angular_dist(lon, dig_zero) / 3.0

        # 3. Kala Bala
        if p in ("Sun", "Jupiter", "Venus"):
            nathonnatha = nathonnatha_day
        elif p in ("Moon", "Mars", "Saturn"):
            nathonnatha = 60.0 - nathonnatha_day
        else:
            nathonnatha = 60.0  # Mercury always strong

        paksha_raw = paksha_deg / 3.0  # 0..60
        if p in ("Moon", "Jupiter", "Venus") or (p == "Mercury"):
            paksha_bala = paksha_raw
        else:
            paksha_bala = 60.0 - paksha_raw
        if p == "Moon":
            paksha_bala *= 2.0  # BPHS doubles Moon's Paksha Bala (0..120)

        tribhaga = 60.0 if (p == tribhaga_lord or p == "Jupiter") else 0.0
        vara_bala = 45.0 if p == day_lord else 0.0
        hora_bala = 60.0 if p == hora_lord else 0.0

        # Ayana Bala (declination-based; northern favors Sun/Mars/Jup/Ven, southern favors Moon/Sat)
        dec = pl["declination"]  # -23.45..+23.45 approx
        dec_norm = max(-24.0, min(24.0, dec))
        if p in ("Sun", "Mars", "Jupiter", "Venus"):
            ayana_bala = (24.0 + dec_norm) * (60.0 / 48.0)
        elif p in ("Moon", "Saturn"):
            ayana_bala = (24.0 - dec_norm) * (60.0 / 48.0)
        else:
            ayana_bala = (24.0 + abs(dec_norm)) * (60.0 / 48.0)
        if p == "Sun":
            ayana_bala *= 2.0  # BPHS doubles Sun's Ayana Bala

        kala_bala = nathonnatha + paksha_bala + tribhaga + vara_bala + hora_bala + ayana_bala

        # 4. Chesta Bala (motional strength)
        if p == "Sun":
            chesta_bala = ayana_bala * 0.5  # Equal to single Ayana Bala
        elif p == "Moon":
            chesta_bala = paksha_raw        # Equal to single Paksha Bala
        else:
            spd = pl["speed_lon"]
            mean_s = MEAN_SPEED[p]
            if spd < 0:
                # Retrograde: high chesta (45..60 scaled by retrograde speed ratio)
                chesta_bala = min(60.0, 48.0 + min(12.0, abs(spd / mean_s) * 10.0))
            elif spd < mean_s * 0.15:
                chesta_bala = 45.0  # Stationary / Vakrarambha
            else:
                ratio = spd / mean_s
                chesta_bala = max(10.0, min(55.0, 30.0 + (1.2 - ratio) * 20.0))

        # 5. Naisargika Bala
        naisargika_bala = PLANET_META[p]["natural_bala"]

        # 6. Drik Bala (net benefic aspect - malefic aspect) / 4
        drik_net = 0.0
        for other in SEVEN_PLANETS:
            if other == p:
                continue
            v = drishti_virupa(other, norm360(lon - planets[other]["longitude"]))
            is_ben = (other in ("Jupiter", "Venus")) or (other == "Mercury") or (other == "Moon" and moon_is_benefic)
            drik_net += v if is_ben else -v
        drik_bala = drik_net / 4.0

        total_virupas = sthana_bala + dig_bala + kala_bala + chesta_bala + naisargika_bala + drik_bala
        total_rupas = total_virupas / 60.0
        min_rupas = SHADBALA_MIN_RUPAS[p]

        # Ishta Phala & Kashta Phala (BPHS Ch. 27): geometric mean of Uchcha & Chesta
        ishta = math.sqrt(max(0.0, uchcha_bala) * max(0.0, chesta_bala))
        kashta = math.sqrt(max(0.0, 60.0 - uchcha_bala) * max(0.0, 60.0 - chesta_bala))

        shadbala[p] = {
            "sthana": round(sthana_bala, 2),
            "sthana_breakdown": {
                "uchcha": round(uchcha_bala, 2),
                "saptavargaja": round(saptavargaja, 2),
                "ojhayugma": round(ojha, 2),
                "kendradi": round(kendradi, 2),
                "drekkana": round(drekkana_b, 2),
            },
            "dig": round(dig_bala, 2),
            "kala": round(kala_bala, 2),
            "kala_breakdown": {
                "nathonnatha": round(nathonnatha, 2),
                "paksha": round(paksha_bala, 2),
                "tribhaga": round(tribhaga, 2),
                "vara": round(vara_bala, 2),
                "hora": round(hora_bala, 2),
                "ayana": round(ayana_bala, 2),
            },
            "chesta": round(chesta_bala, 2),
            "naisargika": round(naisargika_bala, 2),
            "drik": round(drik_bala, 2),
            "total_virupas": round(total_virupas, 2),
            "total_rupas": round(total_rupas, 2),
            "required_rupas": min_rupas,
            "ratio": round(total_rupas / min_rupas, 2),
            "is_strong": total_rupas >= min_rupas,
            "ishta_phala": round(ishta, 2),
            "kashta_phala": round(kashta, 2),
        }

    # Rank planets by Shadbala ratio
    ranked = sorted(SEVEN_PLANETS, key=lambda x: shadbala[x]["ratio"], reverse=True)
    for idx, p in enumerate(ranked, start=1):
        shadbala[p]["rank"] = idx

    # Bhavabala (12 houses): Bhavadhipati + Bhava Dig + Bhava Drishti
    bhavabala: List[Dict[str, Any]] = []
    for h in range(1, 13):
        sign_id = (asc_sign + h - 1) % 12
        lord = SIGN_LORDS[sign_id]
        bhavadhipati = shadbala[lord]["total_virupas"]
        cusp_lon = norm360(asc_lon + (h - 1) * 30.0)

        # Bhava Dig Bala per sign nature (BPHS Ch. 27)
        cat = _sign_dig_category(sign_id)
        strongest_h = {"Nara": 1, "Jalachara": 4, "Chatushpada": 10, "Keeta": 7}[cat]
        dist_h = min((h - strongest_h) % 12, (strongest_h - h) % 12)
        bhava_dig = (6 - dist_h) * 10.0  # 60 max at strongest house, 0 at opposite

        # Bhava Drishti Bala (benefic +, malefic -; Mercury & Jupiter full weight)
        bhava_drishti = 0.0
        for p in SEVEN_PLANETS:
            v = drishti_virupa(p, norm360(cusp_lon - planets[p]["longitude"]))
            if p in ("Jupiter", "Mercury"):
                bhava_drishti += v
            elif p == "Venus" or (p == "Moon" and moon_is_benefic):
                bhava_drishti += v * 0.25
            else:
                bhava_drishti -= v * 0.25

        total_v = bhavadhipati + bhava_dig + bhava_drishti
        bhavabala.append({
            "house": h,
            "sign": SIGN_NAMES[sign_id],
            "lord": lord,
            "bhavadhipati": round(bhavadhipati, 2),
            "bhava_dig": round(bhava_dig, 2),
            "bhava_drishti": round(bhava_drishti, 2),
            "total_virupas": round(total_v, 2),
            "total_rupas": round(total_v / 60.0, 2),
        })

    return {
        "shadbala": shadbala,
        "bhavabala": bhavabala,
        "methodology_note": "Computed per BPHS Ch. 27; Varsha/Masa Adhipati omitted in Kala Bala (standard software variance noted).",
    }


def _trikona_shodhana(points: List[int]) -> List[int]:
    """Trikona Shodhana across Fire (0,4,8), Earth (1,5,9), Air (2,6,10), Water (3,7,11)."""
    res = list(points)
    for start in range(4):
        idxs = [start, start + 4, start + 8]
        m = min(res[i] for i in idxs)
        for i in idxs:
            res[i] -= m
    return res


def _ekadhipatya_shodhana(points: List[int], occupied_signs: set[int]) -> List[int]:
    """Ekadhipatya Shodhana for dual-ruled signs: Mars (0,7), Venus (1,6), Mercury (2,5),
    Jupiter (8,11), Saturn (9,10). Sun(4) & Moon(3) are single-ruled.
    """
    res = list(points)
    pairs = [(0, 7), (1, 6), (2, 5), (8, 11), (9, 10)]
    for a, b in pairs:
        pa, pb = res[a], res[b]
        oa, ob = (a in occupied_signs), (b in occupied_signs)
        if pa == 0 or pb == 0:
            continue
        if oa and ob:
            continue
        if oa and not ob:
            if pb >= pa:
                res[b] = pb - pa
            else:
                res[b] = 0
        elif ob and not oa:
            if pa >= pb:
                res[a] = pa - pb
            else:
                res[a] = 0
        else:
            # Neither occupied
            if pa == pb:
                res[a] = 0
                res[b] = 0
            else:
                m = min(pa, pb)
                res[a] = m if pa == m else pa - m
                res[b] = m if pb == m else pb - m
    return res


def compute_ashtakavarga(
    planets: Dict[str, Dict[str, Any]],
    asc_sign_id: int,
) -> Dict[str, Any]:
    """Compute complete BPHS Ashtakavarga:
    - Bhinnashtakavarga (BAV) for 7 planets + Ascendant (with contributor matrix!)
    - Sarvashtakavarga (SAV) summing STRICTLY to 337
    - Trikona Shodhana, Ekadhipatya Shodhana, and Shodhya Pinda
    """
    ref_signs = {p: planets[p]["sign_id"] for p in SEVEN_PLANETS}
    ref_signs["Ascendant"] = asc_sign_id
    occupied_seven = {planets[p]["sign_id"] for p in SEVEN_PLANETS}

    bav: Dict[str, Dict[str, Any]] = {}
    sav = [0] * 12

    for target, rules in BAV_RULES.items():
        sign_totals = [0] * 12
        by_contributor: Dict[str, List[int]] = {}
        for contrib, offsets in rules.items():
            c_sign = ref_signs[contrib]
            row = [0] * 12
            for off in offsets:
                s_idx = (c_sign + off - 1) % 12
                row[s_idx] = 1
                sign_totals[s_idx] += 1
            by_contributor[contrib] = row

        trikona = _trikona_shodhana(sign_totals)
        ekadhipatya = _ekadhipatya_shodhana(trikona, occupied_seven)
        rashi_pinda = sum(ekadhipatya[i] * RASHI_GUNAKARA[i] for i in range(12))
        graha_pinda = sum(ekadhipatya[planets[p]["sign_id"]] * GRAHA_GUNAKARA[p] for p in SEVEN_PLANETS)
        shodhya_pinda = rashi_pinda + graha_pinda

        bav[target] = {
            "bindus": sign_totals,
            "total": sum(sign_totals),
            "contributors": by_contributor,
            "trikona_shodhana": trikona,
            "ekadhipatya_shodhana": ekadhipatya,
            "rashi_pinda": rashi_pinda,
            "graha_pinda": graha_pinda,
            "shodhya_pinda": shodhya_pinda,
        }

        if target in SEVEN_PLANETS:
            for i in range(12):
                sav[i] += sign_totals[i]

    # House-aligned SAV (starting from Lagna as House 1)
    sav_by_house = [
        {"house": h + 1, "sign_id": (asc_sign_id + h) % 12, "sign": SIGN_NAMES[(asc_sign_id + h) % 12], "bindus": sav[(asc_sign_id + h) % 12]}
        for h in range(12)
    ]

    return {
        "bav": bav,
        "sav": sav,
        "sav_total": sum(sav),  # Mathematical invariant: MUST equal 337!
        "sav_by_house": sav_by_house,
        "signs": SIGN_NAMES,
    }
