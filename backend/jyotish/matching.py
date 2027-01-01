"""Vedic Compatibility / Kundli Milan engine.

Computes:
- North Indian Ashtakoota (36 Gunas) with classical Dosha cancellations
- South Indian Dashakoota (10 Poruthams) including Rajju & Vedha
- Kuja / Manglik Dosha balance check
- Moon sign & Navamsa harmony summary
"""

from __future__ import annotations

from typing import Any, Dict, List

from .constants import NAKSHATRAS, NATURAL_ENEMIES, NATURAL_FRIENDS, SIGN_LORDS, SIGN_NAMES

# Varna hierarchy (0 lowest -> 3 highest per sign)
VARNA_RANK = {
    3: 3, 7: 3, 11: 3,   # Brahmin (Water)
    0: 2, 4: 2, 8: 2,    # Kshatriya (Fire)
    1: 1, 5: 1, 9: 1,    # Vaishya (Earth)
    2: 0, 6: 0, 10: 0,   # Shudra (Air)
}

# Vashya groups by sign_id
def _vashya_group(sign_id: int) -> str:
    return {
        0: "Chatushpada", 1: "Chatushpada", 2: "Manava", 3: "Jalachara",
        4: "Vanachara", 5: "Manava", 6: "Manava", 7: "Keeta",
        8: "Manava", 9: "Jalachara", 10: "Manava", 11: "Jalachara",
    }[sign_id]

VASHYA_SCORE = {
    ("Manava", "Manava"): 2.0, ("Chatushpada", "Chatushpada"): 2.0, ("Jalachara", "Jalachara"): 2.0,
    ("Vanachara", "Vanachara"): 2.0, ("Keeta", "Keeta"): 2.0,
    ("Manava", "Jalachara"): 0.5, ("Manava", "Chatushpada"): 1.0, ("Chatushpada", "Jalachara"): 1.0,
    ("Manava", "Keeta"): 1.0, ("Chatushpada", "Keeta"): 1.0, ("Jalachara", "Keeta"): 1.0,
    ("Vanachara", "Chatushpada"): 0.5, ("Vanachara", "Manava"): 0.0, ("Vanachara", "Jalachara"): 0.5,
}

# Classical Yoni animal enmity/friend pairs
YONI_ENEMIES = {
    ("Cow", "Tiger"), ("Elephant", "Lion"), ("Horse", "Buffalo"),
    ("Dog", "Deer"), ("Rat", "Cat"), ("Serpent", "Mongoose"), ("Monkey", "Sheep"),
}
YONI_FRIENDS = {
    ("Horse", "Dog"), ("Elephant", "Cow"), ("Sheep", "Monkey"),
    ("Serpent", "Deer"), ("Cat", "Rat"), ("Tiger", "Lion"), ("Buffalo", "Cow"),
}

GANA_MATRIX = {
    ("Deva", "Deva"): 6, ("Manushya", "Manushya"): 6, ("Rakshasa", "Rakshasa"): 6,
    ("Deva", "Manushya"): 6, ("Manushya", "Deva"): 5,
    ("Rakshasa", "Deva"): 1, ("Deva", "Rakshasa"): 0,
    ("Manushya", "Rakshasa"): 0, ("Rakshasa", "Manushya"): 1,
}

# Classical Vedha pairs (0-indexed nakshatra IDs that obstruct each other)
VEDHA_PAIRS = {
    (0, 17), (1, 16), (2, 15), (3, 14), (4, 13), (5, 21), (6, 20), (7, 19),
    (8, 18), (9, 26), (10, 25), (11, 24), (12, 23), (13, 22),
}


def _yoni_score(y1: str, y2: str) -> int:
    if y1 == y2:
        return 4
    pair = tuple(sorted([y1, y2]))
    for e in YONI_ENEMIES:
        if tuple(sorted(e)) == pair:
            return 0
    for f in YONI_FRIENDS:
        if tuple(sorted(f)) == pair:
            return 2
    return 1


def _maitri_score(l1: str, l2: str) -> float:
    if l1 == l2:
        return 5.0
    f1 = l2 in NATURAL_FRIENDS[l1]
    f2 = l1 in NATURAL_FRIENDS[l2]
    e1 = l2 in NATURAL_ENEMIES[l1]
    e2 = l1 in NATURAL_ENEMIES[l2]
    if f1 and f2:
        return 5.0
    if (f1 and not e2) or (f2 and not e1):
        return 4.0
    if (not f1 and not e1) and (not f2 and not e2):
        return 3.0
    if (f1 and e2) or (f2 and e1):
        return 1.0
    if (e1 and not f2) or (e2 and not f1):
        return 0.5
    return 0.0


def compute_compatibility(chart_a: Dict[str, Any], chart_b: Dict[str, Any], label_a: str = "Partner A", label_b: str = "Partner B") -> Dict[str, Any]:
    """Compute Ashtakoota (36 Gunas), Dashakoota (10 Poruthams), and Kuja balance."""
    m_a = chart_a["planets"]["Moon"]
    m_b = chart_b["planets"]["Moon"]
    s_a, s_b = m_a["sign_id"], m_b["sign_id"]
    n_a, n_b = m_a["nakshatra_id"], m_b["nakshatra_id"]
    p_a, p_b = m_a["pada"], m_b["pada"]
    na = NAKSHATRAS[n_a]
    nb = NAKSHATRAS[n_b]
    la, lb = SIGN_LORDS[s_a], SIGN_LORDS[s_b]

    # 1. Varna (1)
    varna_pts = 1.0 if VARNA_RANK[s_a] >= VARNA_RANK[s_b] else 0.0
    # 2. Vashya (2)
    vg_a, vg_b = _vashya_group(s_a), _vashya_group(s_b)
    vashya_pts = VASHYA_SCORE.get((vg_a, vg_b), VASHYA_SCORE.get((vg_b, vg_a), 1.0))
    # 3. Tara (3)
    t_ab = ((n_b - n_a) % 27) % 9 + 1
    t_ba = ((n_a - n_b) % 27) % 9 + 1
    bad_tara = {3, 5, 7}
    tara_pts = (1.5 if t_ab not in bad_tara else 0.0) + (1.5 if t_ba not in bad_tara else 0.0)
    # 4. Yoni (4)
    yoni_pts = float(_yoni_score(na["yoni"], nb["yoni"]))
    # 5. Graha Maitri (5)
    maitri_pts = _maitri_score(la, lb)
    # 6. Gana (6)
    gana_pts = float(GANA_MATRIX[(na["gana"], nb["gana"])])
    gana_cancel = None
    if gana_pts <= 1 and maitri_pts >= 4.0:
        gana_cancel = f"Gana tension softened by friendly Moon sign lords ({la} & {lb})"
    # 7. Bhakoot (7)
    r_diff = ((s_b - s_a) % 12) + 1
    bad_bhakoot = {2, 12, 5, 9, 6, 8}
    bhakoot_pts = 0.0 if r_diff in bad_bhakoot else 7.0
    bhakoot_cancel = None
    if bhakoot_pts == 0.0:
        if la == lb:
            bhakoot_cancel = f"Cancelled: both Moon signs share the same lord ({la})"
        elif maitri_pts >= 4.0:
            bhakoot_cancel = f"Cancelled: Moon sign lords ({la} & {lb}) are natural friends"
        elif s_a == s_b:
            bhakoot_cancel = "Cancelled: same Moon sign"
    # 8. Nadi (8)
    nadi_pts = 0.0 if na["nadi"] == nb["nadi"] else 8.0
    nadi_cancel = None
    if nadi_pts == 0.0:
        if s_a == s_b and n_a != n_b:
            nadi_cancel = "Classical exception: same Moon sign, different Nakshatra"
        elif n_a == n_b and s_a != s_b:
            nadi_cancel = "Classical exception: same Nakshatra, different Moon sign"
        elif n_a == n_b and p_a != p_b:
            nadi_cancel = "Classical exception: same Nakshatra, different Pada"
        elif maitri_pts >= 5.0 and bhakoot_pts == 7.0 and gana_pts >= 5.0:
            nadi_cancel = "Mitigated in some texts: strong Maitri, Bhakoot, and Gana"

    ashtakoota = [
        {"koota": "Varna", "max": 1, "score": varna_pts, "a": f"{SIGN_NAMES[s_a]}", "b": f"{SIGN_NAMES[s_b]}", "note": "Spiritual & work temperament"},
        {"koota": "Vashya", "max": 2, "score": vashya_pts, "a": vg_a, "b": vg_b, "note": "Mutual attraction & adaptability"},
        {"koota": "Tara", "max": 3, "score": tara_pts, "a": na["name"], "b": nb["name"], "note": f"Tara counts: {t_ab} / {t_ba}"},
        {"koota": "Yoni", "max": 4, "score": yoni_pts, "a": f"{na['yoni']} ({na['yoni_gender']})", "b": f"{nb['yoni']} ({nb['yoni_gender']})", "note": "Instinctive & physical harmony"},
        {"koota": "Graha Maitri", "max": 5, "score": maitri_pts, "a": la, "b": lb, "note": "Mental wavelength & friendship"},
        {"koota": "Gana", "max": 6, "score": gana_pts, "a": na["gana"], "b": nb["gana"], "note": gana_cancel or "Emotional temperament"},
        {"koota": "Bhakoot", "max": 7, "score": bhakoot_pts, "a": SIGN_NAMES[s_a], "b": SIGN_NAMES[s_b], "note": bhakoot_cancel or f"Rashi axis {r_diff}/{((14 - r_diff) % 12) or 12}"},
        {"koota": "Nadi", "max": 8, "score": nadi_pts, "a": na["nadi"], "b": nb["nadi"], "note": nadi_cancel or "Constitutional / vitality balance"},
    ]
    total_score = sum(k["score"] for k in ashtakoota)

    # South Indian Dashakoota (10 Poruthams)
    dist_nak = ((n_b - n_a) % 27) + 1
    is_vedha = tuple(sorted([n_a, n_b])) in {tuple(sorted(p)) for p in VEDHA_PAIRS}
    same_rajju = na["rajju"] == nb["rajju"]
    dashakoota = [
        {"name": "Dina (Health)", "match": t_ab not in bad_tara, "detail": f"Tara count {t_ab}"},
        {"name": "Gana (Temperament)", "match": gana_pts >= 5, "detail": f"{na['gana']} × {nb['gana']}"},
        {"name": "Mahendra (Prosperity)", "match": dist_nak in (4, 7, 10, 13, 16, 19, 22, 25), "detail": f"Nakshatra count {dist_nak}"},
        {"name": "Stree Deergha (Longevity)", "match": dist_nak >= 13, "detail": f"Distance {dist_nak} (≥13 favored)"},
        {"name": "Yoni (Intimacy)", "match": yoni_pts >= 2, "detail": f"{na['yoni']} × {nb['yoni']}"},
        {"name": "Rashi (Harmony)", "match": bhakoot_pts == 7.0 or bool(bhakoot_cancel), "detail": f"{SIGN_NAMES[s_a]} × {SIGN_NAMES[s_b]}"},
        {"name": "Rashyadhipati (Friendship)", "match": maitri_pts >= 3.0, "detail": f"{la} × {lb}"},
        {"name": "Vashya (Magnetism)", "match": vashya_pts >= 1.0, "detail": f"{vg_a} × {vg_b}"},
        {"name": "Rajju (Bond Strength)", "match": not same_rajju, "detail": f"{na['rajju']} × {nb['rajju']}" + (" (Same Rajju — caution)" if same_rajju else " (Different — good)")},
        {"name": "Vedha (Affliction Check)", "match": not is_vedha, "detail": "Vedha obstruction present" if is_vedha else "No Vedha obstruction"},
    ]

    # Kuja / Manglik Dosha balance
    kuja_a = next((d for d in (chart_a.get("yogas") or {}).get("doshas", []) if "Kuja" in d["name"]), None)
    kuja_b = next((d for d in (chart_b.get("yogas") or {}).get("doshas", []) if "Kuja" in d["name"]), None)
    active_ka = bool(kuja_a and not kuja_a["is_cancelled"])
    active_kb = bool(kuja_b and not kuja_b["is_cancelled"])
    kuja_status = (
        "Both have active Kuja Dosha — traditionally considered balanced/neutralized" if (active_ka and active_kb)
        else "Neither has active Kuja Dosha — clear" if (not active_ka and not active_kb)
        else f"One chart has active Kuja Dosha ({label_a if active_ka else label_b}); consult classical cancellations & D9 Venus/7th house."
    )

    verdict = (
        "Highly Compatible" if total_score >= 28
        else "Good Compatibility" if total_score >= 21
        else "Average (Review Exceptions)" if total_score >= 18
        else "Low Score (Seek Detailed Review)"
    )

    return {
        "labels": {"a": label_a, "b": label_b},
        "total_score": round(total_score, 1),
        "max_score": 36,
        "verdict": verdict,
        "ashtakoota": ashtakoota,
        "dashakoota": dashakoota,
        "poruthams_matched": sum(1 for d in dashakoota if d["match"]),
        "dosha_summary": {
            "nadi_dosha": nadi_pts == 0.0,
            "nadi_cancellation": nadi_cancel,
            "bhakoot_dosha": bhakoot_pts == 0.0,
            "bhakoot_cancellation": bhakoot_cancel,
            "kuja_a": kuja_a["severity"] if kuja_a else "None",
            "kuja_b": kuja_b["severity"] if kuja_b else "None",
            "kuja_balance": kuja_status,
        },
        "disclaimer": "Compatibility scores reflect traditional Ashtakoota/Dashakoota lunar rules and should be viewed alongside communication, values, and mutual respect — never as a deterministic judgment.",
    }
