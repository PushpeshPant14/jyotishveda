"""Classical Shodashvarga (16 Divisional Charts) & Vimshopaka Bala per BPHS.

Supports D1, D2 (Parashari & Kashinath/Jagannatha options), D3, D4, D7, D9,
D10, D12, D16, D20, D24, D27, D30 (classical unequal), D40, D45, D60 + deities.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from .constants import (
    D60_DEITIES,
    NATURAL_ENEMIES,
    NATURAL_FRIENDS,
    PLANET_OWNED_SIGNS,
    PUSHKARA_BHAGA_DEGREE,
    PUSHKARA_NAVAMSA_INDICES,
    SEVEN_PLANETS,
    SIGN_LORDS,
    SIGN_NAMES,
    SIGN_SANSKRIT,
    SIGNS,
    EXALTATION,
    DEBILITATION,
    MOOLATRIKONA,
)

VARGA_META: List[Dict[str, Any]] = [
    {"id": "D1", "n": 1, "name": "Rashi", "sanskrit": "Rashi", "signification": "Physical body, general destiny, overall life"},
    {"id": "D2", "n": 2, "name": "Hora", "sanskrit": "Hora", "signification": "Wealth, resources, family sustenance"},
    {"id": "D3", "n": 3, "name": "Drekkana", "sanskrit": "Drekkana", "signification": "Siblings, courage, initiative, energy"},
    {"id": "D4", "n": 4, "name": "Chaturthamsa", "sanskrit": "Chaturthamsa", "signification": "Property, fixed assets, home, fortune"},
    {"id": "D7", "n": 7, "name": "Saptamsa", "sanskrit": "Saptamsa", "signification": "Progeny, creative lineage, fertility"},
    {"id": "D9", "n": 9, "name": "Navamsa", "sanskrit": "Navamsa", "signification": "Marriage, dharma, inner strength, fruit of karma"},
    {"id": "D10", "n": 10, "name": "Dasamsa", "sanskrit": "Dasamsa", "signification": "Career, profession, status, public deeds"},
    {"id": "D12", "n": 12, "name": "Dwadasamsa", "sanskrit": "Dwadasamsa", "signification": "Parents, ancestry, inherited karma"},
    {"id": "D16", "n": 16, "name": "Shodasamsa", "sanskrit": "Shodasamsa", "signification": "Vehicles, comforts, pleasures, conveyances"},
    {"id": "D20", "n": 20, "name": "Vimsamsa", "sanskrit": "Vimsamsa", "signification": "Spiritual practice, upasana, devotion"},
    {"id": "D24", "n": 24, "name": "Chaturvimsamsa", "sanskrit": "Siddhamsa", "signification": "Higher education, learning, scholarship"},
    {"id": "D27", "n": 27, "name": "Bhamsa", "sanskrit": "Saptavimsamsa", "signification": "Strengths, stamina, constitutional vulnerabilities"},
    {"id": "D30", "n": 30, "name": "Trimsamsa", "sanskrit": "Trimsamsa", "signification": "Arishta, hardships, hidden traits, resilience"},
    {"id": "D40", "n": 40, "name": "Khavedamsa", "sanskrit": "Khavedamsa", "signification": "Maternal heritage, auspicious/inauspicious effects"},
    {"id": "D45", "n": 45, "name": "Akshavedamsa", "sanskrit": "Akshavedamsa", "signification": "Paternal heritage, character, moral conduct"},
    {"id": "D60", "n": 60, "name": "Shashtiamsa", "sanskrit": "Shashtiamsa", "signification": "Past-life root karma, fine differentiation"},
]


def _varga_sign(lon: float, varga_id: str, hora_mode: str = "parashari") -> Tuple[int, float, str | None]:
    """Return (sign_id 0..11, degree_within_varga_sign 0..30, optional_deity_name)."""
    lon = lon % 360.0
    sign = int(lon // 30.0) % 12
    deg = lon - sign * 30.0
    is_odd = (sign % 2 == 0)  # Aries=0 is odd (1st sign)
    modality = sign % 3       # 0=Movable, 1=Fixed, 2=Dual
    deity = None

    if varga_id == "D1":
        return sign, deg, None

    if varga_id == "D2":
        part = int(deg // 15.0)
        rem = (deg - part * 15.0) * 2.0
        if hora_mode == "kashinath":
            # Kashinath/Jagannatha Hora: continuous sign progression per day/night
            if is_odd:
                v_sign = sign if part == 0 else (sign + 11) % 12
            else:
                v_sign = (sign + 11) % 12 if part == 0 else sign
        else:
            # Classical BPHS Parashari Hora: Sun (Leo=4) / Moon (Cancer=3)
            if is_odd:
                v_sign = 4 if part == 0 else 3
            else:
                v_sign = 3 if part == 0 else 4
        return v_sign, rem, ("Surya Hora" if v_sign == 4 else "Chandra Hora") if hora_mode == "parashari" else None

    if varga_id == "D3":
        part = int(deg // 10.0)
        rem = (deg - part * 10.0) * 3.0
        v_sign = (sign + part * 4) % 12  # 1st, 5th, 9th
        return v_sign, rem, None

    if varga_id == "D4":
        part = int(deg // 7.5)
        rem = (deg - part * 7.5) * 4.0
        v_sign = (sign + part * 3) % 12  # 1st, 4th, 7th, 10th
        return v_sign, rem, None

    if varga_id == "D7":
        span = 30.0 / 7.0
        part = min(int(deg // span), 6)
        rem = (deg - part * span) * 7.0
        start = sign if is_odd else (sign + 6) % 12
        return (start + part) % 12, rem, None

    if varga_id == "D9":
        span = 30.0 / 9.0
        part = min(int(deg // span), 8)
        rem = (deg - part * span) * 9.0
        # Fire->Aries(0), Earth->Capricorn(9), Air->Libra(6), Water->Cancer(3)
        starts = {0: 0, 1: 9, 2: 6, 3: 3}
        start = starts[sign % 4]
        return (start + part) % 12, rem, None

    if varga_id == "D10":
        part = min(int(deg // 3.0), 9)
        rem = (deg - part * 3.0) * 10.0
        start = sign if is_odd else (sign + 8) % 12  # 9th from sign for even signs
        return (start + part) % 12, rem, None

    if varga_id == "D12":
        part = min(int(deg // 2.5), 11)
        rem = (deg - part * 2.5) * 12.0
        return (sign + part) % 12, rem, None

    if varga_id == "D16":
        span = 30.0 / 16.0
        part = min(int(deg // span), 15)
        rem = (deg - part * span) * 16.0
        start = {0: 0, 1: 4, 2: 8}[modality]  # Movable->Ar, Fixed->Le, Dual->Sg
        return (start + part) % 12, rem, None

    if varga_id == "D20":
        span = 30.0 / 20.0
        part = min(int(deg // span), 19)
        rem = (deg - part * span) * 20.0
        start = {0: 0, 1: 8, 2: 4}[modality]  # Movable->Ar, Fixed->Sg, Dual->Le
        return (start + part) % 12, rem, None

    if varga_id == "D24":
        span = 30.0 / 24.0
        part = min(int(deg // span), 23)
        rem = (deg - part * span) * 24.0
        start = 4 if is_odd else 3  # Odd->Leo, Even->Cancer
        return (start + part) % 12, rem, None

    if varga_id == "D27":
        span = 30.0 / 27.0
        part = min(int(deg // span), 26)
        rem = (deg - part * span) * 27.0
        start = {0: 0, 1: 3, 2: 6, 3: 9}[sign % 4]  # Fire->Ar, Earth->Cn, Air->Li, Water->Cp
        return (start + part) % 12, rem, None

    if varga_id == "D30":
        # Classical BPHS unequal Trimsamsa!
        if is_odd:
            if deg < 5.0:
                return 0, deg * 6.0, "Mars"      # Aries
            elif deg < 10.0:
                return 10, (deg - 5.0) * 6.0, "Saturn"  # Aquarius
            elif deg < 18.0:
                return 8, (deg - 10.0) * (30.0 / 8.0), "Jupiter"  # Sagittarius
            elif deg < 25.0:
                return 2, (deg - 18.0) * (30.0 / 7.0), "Mercury"  # Gemini
            else:
                return 6, (deg - 25.0) * 6.0, "Venus"    # Libra
        else:
            if deg < 5.0:
                return 1, deg * 6.0, "Venus"     # Taurus
            elif deg < 12.0:
                return 5, (deg - 5.0) * (30.0 / 7.0), "Mercury"  # Virgo
            elif deg < 20.0:
                return 11, (deg - 12.0) * (30.0 / 8.0), "Jupiter" # Pisces
            elif deg < 25.0:
                return 9, (deg - 20.0) * 6.0, "Saturn"   # Capricorn
            else:
                return 7, (deg - 25.0) * 6.0, "Mars"     # Scorpio

    if varga_id == "D40":
        span = 30.0 / 40.0
        part = min(int(deg // span), 39)
        rem = (deg - part * span) * 40.0
        start = 0 if is_odd else 6  # Odd->Aries, Even->Libra
        return (start + part) % 12, rem, None

    if varga_id == "D45":
        span = 30.0 / 45.0
        part = min(int(deg // span), 44)
        rem = (deg - part * span) * 45.0
        start = {0: 0, 1: 4, 2: 8}[modality]  # Movable->Ar, Fixed->Le, Dual->Sg
        return (start + part) % 12, rem, None

    if varga_id == "D60":
        span = 0.5  # 30' per Shashtiamsa
        part = min(int(deg // span), 59)
        rem = (deg - part * span) * 60.0
        v_sign = (sign + part) % 12
        deity = D60_DEITIES[part] if is_odd else D60_DEITIES[59 - part]
        return v_sign, rem, deity

    raise ValueError(f"Unsupported varga: {varga_id}")


# Vimshopaka Bala dignity scores (out of 20) per BPHS Ch. 6
# Note: in varga charts, friendship is purely Naisargika (natural)
def _varga_dignity_score(planet: str, v_sign: int, v_deg: float, is_d1: bool = False) -> Tuple[str, float]:
    """Return (dignity_label, vimshopaka_weight_out_of_20)."""
    if planet in ("Rahu", "Ketu"):
        ex_s = EXALTATION[planet][0]
        db_s = DEBILITATION[planet][0]
        if v_sign == ex_s:
            return "Exalted", 20.0
        if v_sign == db_s:
            return "Debilitated", 5.0
        lord = SIGN_LORDS[v_sign]
        if v_sign in PLANET_OWNED_SIGNS[planet]:
            return "Own", 20.0
        if lord in NATURAL_FRIENDS[planet]:
            return "Friend", 15.0
        if lord in NATURAL_ENEMIES[planet]:
            return "Enemy", 7.0
        return "Neutral", 10.0

    # Check Moolatrikona (only classically full-range on D1; on higher vargas sign-based)
    mt_s, mt_a, mt_b = MOOLATRIKONA[planet]
    if v_sign == EXALTATION[planet][0]:
        return "Exalted", 20.0
    if v_sign == DEBILITATION[planet][0]:
        return "Debilitated", 5.0
    if v_sign == mt_s and ((mt_a <= v_deg < mt_b) or (not is_d1 and v_sign != EXALTATION[planet][0])):
        if v_sign == mt_s and v_deg >= mt_a and v_deg < mt_b:
            return "Moolatrikona", 20.0
    if v_sign in PLANET_OWNED_SIGNS[planet]:
        return "Own", 20.0
    lord = SIGN_LORDS[v_sign]
    if lord in NATURAL_FRIENDS[planet]:
        return "Friend", 15.0
    if lord in NATURAL_ENEMIES[planet]:
        return "Enemy", 7.0
    return "Neutral", 10.0


# Classical BPHS Vimshopaka weight schemes (sum = 20 in each!)
VIMSHOPAKA_WEIGHTS: Dict[str, Dict[str, float]] = {
    "Shadvarga": {"D1": 6, "D2": 2, "D3": 4, "D9": 5, "D12": 2, "D30": 1},
    "Saptavarga": {"D1": 5, "D2": 2, "D3": 3, "D7": 2.5, "D9": 4.5, "D12": 2, "D30": 1},
    "Dashavarga": {"D1": 3, "D2": 1.5, "D3": 1.5, "D7": 1.5, "D9": 1.5, "D10": 1.5, "D12": 1.5, "D16": 1.5, "D30": 1.5, "D60": 5},
    "Shodashvarga": {
        "D1": 3.5, "D2": 1, "D3": 1, "D4": 0.5, "D7": 0.5, "D9": 3, "D10": 0.5, "D12": 0.5,
        "D16": 2, "D20": 0.5, "D24": 0.5, "D27": 0.5, "D30": 1, "D40": 0.5, "D45": 0.5, "D60": 4,
    },
}


def compute_all_vargas(
    planets: Dict[str, Dict[str, Any]],
    asc_lon: float | None = None,
    hora_mode: str = "parashari",
) -> Dict[str, Any]:
    """Compute all 16 Shodashvarga charts, Vargottama flags, Pushkara indicators, and Vimshopaka Bala."""
    vargas: Dict[str, Any] = {}
    d1_signs = {p: planets[p]["sign_id"] for p in planets}

    for meta in VARGA_META:
        vid = meta["id"]
        placements: Dict[str, Any] = {}
        asc_v_sign = None
        if asc_lon is not None:
            a_s, a_d, a_deity = _varga_sign(asc_lon, vid, hora_mode=hora_mode)
            asc_v_sign = a_s
            placements["Ascendant"] = {
                "sign_id": a_s,
                "sign": SIGN_NAMES[a_s],
                "sign_sanskrit": SIGN_SANSKRIT[a_s],
                "degree": round(a_d, 4),
                "house": 1,
                "deity": a_deity,
            }

        for p_name, p_data in planets.items():
            v_s, v_d, deity = _varga_sign(p_data["longitude"], vid, hora_mode=hora_mode)
            house = ((v_s - asc_v_sign) % 12) + 1 if asc_v_sign is not None else None
            dignity, score20 = _varga_dignity_score(p_name, v_s, v_d, is_d1=(vid == "D1"))
            placements[p_name] = {
                "sign_id": v_s,
                "sign": SIGN_NAMES[v_s],
                "sign_sanskrit": SIGN_SANSKRIT[v_s],
                "degree": round(v_d, 4),
                "house": house,
                "dignity": dignity,
                "score20": score20,
                "is_vargottama": (vid == "D9" and v_s == d1_signs[p_name]),
                "deity": deity,
                "is_retrograde": p_data.get("is_retrograde", False),
            }

        vargas[vid] = {
            **meta,
            "asc_sign_id": asc_v_sign,
            "placements": placements,
        }

    # Vimshopaka Bala summary for each planet across all 4 classical schemes
    vimshopaka: Dict[str, Dict[str, float]] = {}
    for p_name in SEVEN_PLANETS:
        vimshopaka[p_name] = {}
        for scheme, weights in VIMSHOPAKA_WEIGHTS.items():
            total = 0.0
            for vid, w in weights.items():
                score20 = vargas[vid]["placements"][p_name]["score20"]
                total += (score20 / 20.0) * w
            vimshopaka[p_name][scheme] = round(total, 2)

    # Vargottama & Pushkara Navamsa / Pushkara Bhaga flags
    special_flags: Dict[str, Dict[str, bool]] = {}
    for p_name, p_data in planets.items():
        s_id = p_data["sign_id"]
        deg = p_data["degree"]
        elem = SIGNS[s_id]["element"]
        nav_idx = min(int(deg // (30.0 / 9.0)), 8)
        pb_deg = PUSHKARA_BHAGA_DEGREE[elem]
        special_flags[p_name] = {
            "vargottama": vargas["D9"]["placements"][p_name]["is_vargottama"],
            "pushkara_navamsa": nav_idx in PUSHKARA_NAVAMSA_INDICES[elem],
            "pushkara_bhaga": abs(deg - pb_deg) <= 1.0,
        }

    return {
        "vargas": vargas,
        "vimshopaka": vimshopaka,
        "special_flags": special_flags,
        "hora_mode": hora_mode,
    }
