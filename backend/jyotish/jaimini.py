"""Classical Jaimini Upadesha Sutras module.

Includes:
- Chara Karakas (both 7-karaka K.N. Rao & 8-karaka BPHS modes)
- Karakamsa (AK sign in D9 projected onto D1) & Swamsa
- All 12 Arudha Padas (A1/AL through A12 including Upapada Lagna UL)
  with classical 1st/7th house jump exceptions
- Rashi Drishti (Sign Aspects)
- Argala & Virodhargala (Intervention & Obstruction)
"""

from __future__ import annotations

from typing import Any, Dict, List

from .constants import SEVEN_PLANETS, SIGN_LORDS, SIGN_NAMES, SIGNS

KARAKA_7_LABELS = [
    ("AK", "Atmakaraka", "Soul, core destiny, life purpose"),
    ("AmK", "Amatyakaraka", "Career, intellect, trusted counsel"),
    ("BK", "Bhratrikaraka", "Siblings, guru, courage"),
    ("MK", "Matrikaraka", "Mother, emotions, home, learning"),
    ("PK", "Putrakaraka", "Children, creativity, intelligence"),
    ("GK", "Gnatikaraka", "Obstacles, rivalry, health, relatives"),
    ("DK", "Darakaraka", "Spouse, partnerships, relationships"),
]

KARAKA_8_LABELS = [
    ("AK", "Atmakaraka", "Soul, core destiny, life purpose"),
    ("AmK", "Amatyakaraka", "Career, intellect, trusted counsel"),
    ("BK", "Bhratrikaraka", "Siblings, guru, courage"),
    ("MK", "Matrikaraka", "Mother, emotions, home, learning"),
    ("PiK", "Pitrikaraka", "Father, authority, lineage"),
    ("PK", "Putrakaraka", "Children, creativity, intelligence"),
    ("GK", "Gnatikaraka", "Obstacles, rivalry, health, relatives"),
    ("DK", "Darakaraka", "Spouse, partnerships, relationships"),
]


def _compute_karakas(planets: Dict[str, Dict[str, Any]], include_rahu: bool) -> List[Dict[str, Any]]:
    candidates = []
    pool = SEVEN_PLANETS + (["Rahu"] if include_rahu else [])
    for p in pool:
        raw_deg = planets[p]["degree"]
        eff_deg = (30.0 - raw_deg) if p == "Rahu" else raw_deg
        candidates.append((eff_deg, p, raw_deg))
    candidates.sort(key=lambda x: x[0], reverse=True)
    labels = KARAKA_8_LABELS if include_rahu else KARAKA_7_LABELS
    result = []
    for i, (eff_deg, p_name, raw_deg) in enumerate(candidates):
        code, full_name, meaning = labels[i]
        result.append({
            "code": code,
            "title": full_name,
            "planet": p_name,
            "sign": planets[p_name]["sign"],
            "raw_degree": round(raw_deg, 4),
            "effective_degree": round(eff_deg, 4),
            "note": "Reversed degree (30° − longitude mod 30°)" if p_name == "Rahu" else "Degree within sign",
            "meaning": meaning,
        })
    return result


def rashi_aspects_of(sign_id: int) -> List[int]:
    """Jaimini Rashi Drishti:
    - Movable (0,3,6,9) aspects all Fixed EXCEPT adjacent.
    - Fixed (1,4,7,10) aspects all Movable EXCEPT adjacent.
    - Dual (2,5,8,11) aspects the other 3 Dual signs.
    """
    mod = sign_id % 3
    if mod == 0:  # Movable
        return [s for s in (1, 4, 7, 10) if abs(s - sign_id) not in (1, 11)]
    if mod == 1:  # Fixed
        return [s for s in (0, 3, 6, 9) if abs(s - sign_id) not in (1, 11)]
    return [s for s in (2, 5, 8, 11) if s != sign_id]


def _arudha_pada_sign(house_sign_id: int, lord_sign_id: int) -> tuple[int, bool]:
    """Classical Jaimini Arudha calculation with 1st/7th house jump exception:
    Count from house sign to lord sign; add same distance from lord sign.
    If resulting pada lands in the 1st or 7th from the original house, add 10th (9 signs forward).
    """
    dist = (lord_sign_id - house_sign_id) % 12
    arudha = (lord_sign_id + dist) % 12
    rel = (arudha - house_sign_id) % 12
    jumped = False
    if rel in (0, 6):  # Lands in same sign (1st) or opposite sign (7th)
        arudha = (arudha + 9) % 12  # 10th house from itself
        jumped = True
    return arudha, jumped


def compute_jaimini(
    planets: Dict[str, Dict[str, Any]],
    asc_sign_id: int,
    d9_placements: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """Compute complete Jaimini Sutras profile."""
    karakas_7 = _compute_karakas(planets, include_rahu=False)
    karakas_8 = _compute_karakas(planets, include_rahu=True)

    ak_planet = karakas_7[0]["planet"]
    karakamsa_sign_id = d9_placements[ak_planet]["sign_id"]
    d9_asc_sign_id = d9_placements["Ascendant"]["sign_id"] if "Ascendant" in d9_placements else karakamsa_sign_id

    # Arudha Padas A1..A12 (A1=AL, A12=UL/Upapada Lagna)
    pada_labels = {
        1: "AL (Arudha Lagna)",
        2: "A2 (Dhana Pada)",
        3: "A3 (Vikrama Pada)",
        4: "A4 (Matri Pada)",
        5: "A5 (Mantra Pada)",
        6: "A6 (Roga Pada)",
        7: "A7 (Dara Pada)",
        8: "A8 (Mrityu Pada)",
        9: "A9 (Bhagya Pada)",
        10: "A10 (Rajya Pada)",
        11: "A11 (Labha Pada)",
        12: "UL (Upapada Lagna)",
    }
    arudhas: List[Dict[str, Any]] = []
    for h in range(1, 13):
        h_sign = (asc_sign_id + h - 1) % 12
        lord = SIGN_LORDS[h_sign]
        l_sign = planets[lord]["sign_id"]
        a_sign, jumped = _arudha_pada_sign(h_sign, l_sign)
        arudhas.append({
            "house": h,
            "code": "AL" if h == 1 else ("UL" if h == 12 else f"A{h}"),
            "label": pada_labels[h],
            "house_sign": SIGN_NAMES[h_sign],
            "lord": lord,
            "lord_sign": SIGN_NAMES[l_sign],
            "arudha_sign_id": a_sign,
            "arudha_sign": SIGN_NAMES[a_sign],
            "arudha_house_from_lagna": ((a_sign - asc_sign_id) % 12) + 1,
            "exception_applied": jumped,
        })

    # Rashi Drishti table for all 12 signs
    rashi_drishti = [
        {
            "sign_id": s,
            "sign": SIGN_NAMES[s],
            "modality": SIGNS[s]["modality"],
            "aspects": [SIGN_NAMES[t] for t in rashi_aspects_of(s)],
            "aspect_ids": rashi_aspects_of(s),
            "planets_here": [p for p in planets if planets[p]["sign_id"] == s],
        }
        for s in range(12)
    ]

    # Argala & Virodhargala for each house (from Lagna)
    sign_occupants: Dict[int, List[str]] = {s: [] for s in range(12)}
    for p, pd in planets.items():
        sign_occupants[pd["sign_id"]].append(p)

    argala_table: List[Dict[str, Any]] = []
    # (argala_offset, obstruction_offset, type_name) — offsets 0-indexed from house
    pairs = [
        (1, 11, "2nd House (Dhana/Sustenance)", False),
        (3, 9, "4th House (Sukha/Foundation)", False),
        (10, 2, "11th House (Labha/Gains)", False),
        (4, 8, "5th House (Secondary Intellect)", True),
    ]
    for h in range(1, 13):
        h_sign = (asc_sign_id + h - 1) % 12
        interventions = []
        for a_off, v_off, lbl, is_sec in pairs:
            a_s = (h_sign + a_off) % 12
            v_s = (h_sign + v_off) % 12
            a_pls = sign_occupants[a_s]
            v_pls = sign_occupants[v_s]
            if a_pls or v_pls:
                net = (
                    "Unobstructed Argala" if a_pls and not v_pls
                    else "Obstructed (Virodhargala)" if a_pls and len(v_pls) >= len(a_pls)
                    else "Argala Prevails" if a_pls and len(a_pls) > len(v_pls)
                    else "Only Virodhargala Present"
                )
                interventions.append({
                    "source": lbl,
                    "secondary": is_sec,
                    "argala_planets": a_pls,
                    "argala_sign": SIGN_NAMES[a_s],
                    "virodha_planets": v_pls,
                    "virodha_sign": SIGN_NAMES[v_s],
                    "status": net,
                })
        # Check malefic 3rd Viparita Argala
        third_malefics = [p for p in sign_occupants[(h_sign + 2) % 12] if p in ("Sun", "Mars", "Saturn", "Rahu", "Ketu")]
        if len(third_malefics) >= 3:
            interventions.append({
                "source": "3rd House (Viparita Argala)",
                "secondary": True,
                "argala_planets": third_malefics,
                "argala_sign": SIGN_NAMES[(h_sign + 2) % 12],
                "virodha_planets": [],
                "virodha_sign": "",
                "status": "Viparita Argala (3+ malefics in 3rd)",
            })
        argala_table.append({
            "house": h,
            "sign": SIGN_NAMES[h_sign],
            "interventions": interventions,
        })

    # Key Karakamsa insights (1st, 10th, 12th from Karakamsa)
    km_house_from_d1 = ((karakamsa_sign_id - asc_sign_id) % 12) + 1
    km_planets_d9 = [p for p, d in d9_placements.items() if p != "Ascendant" and d["sign_id"] == karakamsa_sign_id]
    km_12th_d9 = [p for p, d in d9_placements.items() if p != "Ascendant" and d["sign_id"] == (karakamsa_sign_id + 11) % 12]
    km_10th_d9 = [p for p, d in d9_placements.items() if p != "Ascendant" and d["sign_id"] == (karakamsa_sign_id + 9) % 12]

    return {
        "karakas_7": karakas_7,
        "karakas_8": karakas_8,
        "karakamsa": {
            "atmakaraka": ak_planet,
            "sign_id": karakamsa_sign_id,
            "sign": SIGN_NAMES[karakamsa_sign_id],
            "house_in_d1": km_house_from_d1,
            "swamsa_d9_asc": SIGN_NAMES[d9_asc_sign_id],
            "planets_in_karakamsa_d9": km_planets_d9,
            "planets_in_10th_from_km_d9": km_10th_d9,
            "planets_in_12th_from_km_d9": km_12th_d9,
            "note": "12th from Karakamsa shows Ishta Devata / liberation tendencies in Jaimini Sutras.",
        },
        "arudha_padas": arudhas,
        "rashi_drishti": rashi_drishti,
        "argala": argala_table,
    }
