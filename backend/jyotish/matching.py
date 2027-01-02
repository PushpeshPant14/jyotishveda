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

    def _koota_status(pts: float, max_pts: float, cancelled: str | None = None) -> str:
        if cancelled:
            return "Cancelled"
        ratio = pts / max(1.0, max_pts)
        if ratio >= 0.75:
            return "Strong"
        if ratio >= 0.45:
            return "Moderate"
        return "Needs Awareness"

    ashtakoota = [
        {
            "koota": "Varna", "max": 1, "score": varna_pts,
            "a": f"{SIGN_NAMES[s_a]}", "b": f"{SIGN_NAMES[s_b]}",
            "note": "Spiritual & work temperament",
            "pillar": "Values & Growth",
            "status": _koota_status(varna_pts, 1),
            "plain_meaning": "Traditional reflection of personal growth pace, humility, and shared values.",
            "interpretation": (
                "Both partners naturally respect each other's ambitions and pace."
                if varna_pts >= 1.0
                else "Slightly different drives around ambition and duty — value each other's distinct role rather than comparing."
            ),
            "action_tip": "Talk openly about long-term goals and what success looks like to each of you.",
        },
        {
            "koota": "Vashya", "max": 2, "score": vashya_pts,
            "a": vg_a, "b": vg_b,
            "note": "Mutual attraction & adaptability",
            "pillar": "Bond & Flow",
            "status": _koota_status(vashya_pts, 2),
            "plain_meaning": "Natural magnetism, comfort level, and willingness to adapt in day-to-day choices.",
            "interpretation": (
                f"Both share balanced adaptability ({vg_a} × {vg_b}), easing daily compromise."
                if vashya_pts >= 1.5
                else f"Complementary styles ({vg_a} × {vg_b}) — give space so neither feels steered."
            ),
            "action_tip": "Alternate taking the lead on weekend plans, budgets, and decisions.",
        },
        {
            "koota": "Tara", "max": 3, "score": tara_pts,
            "a": na["name"], "b": nb["name"],
            "note": f"Tara counts: {t_ab} / {t_ba}",
            "pillar": "Emotional & Daily",
            "status": _koota_status(tara_pts, 3),
            "plain_meaning": "Checks whether your birth-star rhythms support everyday comfort, calm, and mutual timing.",
            "interpretation": (
                f"Both lunar star counts ({t_ab} and {t_ba}) sit in supportive rhythm."
                if tara_pts >= 3.0
                else f"One-way supportive rhythm (counts {t_ab} / {t_ba}) — keep communication warm during hectic weeks."
                if tara_pts >= 1.5
                else f"Contrasting lunar rhythms (counts {t_ab} / {t_ba}) — deliberate rest and patience smooth friction."
            ),
            "action_tip": "Notice when one person feels overloaded and avoid heavy debates late at night.",
        },
        {
            "koota": "Yoni", "max": 4, "score": yoni_pts,
            "a": f"{na['yoni']} ({na['yoni_gender']})", "b": f"{nb['yoni']} ({nb['yoni_gender']})",
            "note": "Instinctive & physical harmony",
            "pillar": "Bond & Vitality",
            "status": _koota_status(yoni_pts, 4),
            "plain_meaning": "Traditional animal-symbol check for instinctive comfort, affection, and physical closeness.",
            "interpretation": (
                f"Strong natural comfort ({na['yoni']} × {nb['yoni']}) supports warmth and affection."
                if yoni_pts >= 3
                else f"Balanced closeness ({na['yoni']} × {nb['yoni']}) that deepens through trust and quality time."
                if yoni_pts >= 2
                else f"Different instinctual pacing ({na['yoni']} × {nb['yoni']}) — honesty about needs bridges gaps easily."
            ),
            "action_tip": "Share affection preferences clearly instead of expecting the other person to guess.",
        },
        {
            "koota": "Graha Maitri", "max": 5, "score": maitri_pts,
            "a": la, "b": lb,
            "note": "Mental wavelength & friendship",
            "pillar": "Mental & Friendship",
            "status": _koota_status(maitri_pts, 5),
            "plain_meaning": "Checks whether your Moon-sign rulers are natural friends — one of the strongest indicators of real friendship.",
            "interpretation": (
                f"Moon rulers {la} & {lb} share strong friendship — easy conversation and emotional understanding."
                if maitri_pts >= 4.0
                else f"Moon rulers {la} & {lb} are neutral — steady respect builds a calm friendship over time."
                if maitri_pts >= 3.0
                else f"Moon rulers {la} & {lb} think differently — treat differences as fresh perspective, not opposition."
            ),
            "action_tip": "Protect weekly unhurried conversation with zero phones around.",
        },
        {
            "koota": "Gana", "max": 6, "score": gana_pts,
            "a": na["gana"], "b": nb["gana"],
            "note": gana_cancel or "Emotional temperament",
            "pillar": "Emotional & Daily",
            "status": _koota_status(gana_pts, 6, gana_cancel),
            "plain_meaning": "Compares core reaction styles: Deva (gentle/harmonizing), Manushya (balanced/practical), Rakshasa (bold/intense).",
            "interpretation": gana_cancel or (
                f"Matching or naturally compatible temperaments ({na['gana']} × {nb['gana']}) keep reactions predictable."
                if gana_pts >= 5
                else f"Different emotional tempos ({na['gana']} × {nb['gana']}) — directness vs gentleness takes conscious practice."
            ),
            "action_tip": "Agree on a cool-down rule (15-minute pause) whenever discussions feel sharp.",
        },
        {
            "koota": "Bhakoot", "max": 7, "score": bhakoot_pts,
            "a": SIGN_NAMES[s_a], "b": SIGN_NAMES[s_b],
            "note": bhakoot_cancel or f"Rashi axis {r_diff}/{((14 - r_diff) % 12) or 12}",
            "pillar": "Emotional & Daily",
            "status": _koota_status(bhakoot_pts, 7, bhakoot_cancel),
            "plain_meaning": "Compares the house distance between your Moon signs — traditionally linked to emotional flow and shared household rhythm.",
            "interpretation": bhakoot_cancel or (
                f"{SIGN_NAMES[s_a]} × {SIGN_NAMES[s_b]} form a supportive lunar axis ({r_diff}/{((14 - r_diff) % 12) or 12}) for long-term harmony."
                if bhakoot_pts == 7.0
                else f"Lunar axis {r_diff}/{((14 - r_diff) % 12) or 12} suggests contrasting emotional priorities; structure helps."
            ),
            "action_tip": "Align early on household routines, savings expectations, and family boundaries.",
        },
        {
            "koota": "Nadi", "max": 8, "score": nadi_pts,
            "a": na["nadi"], "b": nb["nadi"],
            "note": nadi_cancel or "Constitutional / vitality balance",
            "pillar": "Bond & Vitality",
            "status": _koota_status(nadi_pts, 8, nadi_cancel),
            "plain_meaning": "Traditional energy/temperament balance check (Adi/Madhya/Antya). Modern couples should read this as cultural symbolism — not medical advice.",
            "interpretation": nadi_cancel or (
                f"Different Nadis ({na['nadi']} × {nb['nadi']}) — classically favored for complementary energy."
                if nadi_pts == 8.0
                else f"Same Nadi ({na['nadi']}). Classical texts often soften this via sign/lord/D9 checks; it is NOT a scientific health verdict."
            ),
            "action_tip": "Focus on real-world lifestyle habits and standard medical guidance if planning a family.",
        },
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

    # Kuja / Manglik Dosha balance from Lagna, Moon AND Venus + Papa Samyam intensity index
    kuja_houses = {1, 2, 4, 7, 8, 12}
    def _manglik_refs(ch: Dict[str, Any]) -> Dict[str, Any]:
        mars_s = ch["planets"]["Mars"]["sign_id"]
        moon_s = ch["planets"]["Moon"]["sign_id"]
        ven_s = ch["planets"]["Venus"]["sign_id"]
        from_moon = ((mars_s - moon_s) % 12) + 1
        from_venus = ((mars_s - ven_s) % 12) + 1
        from_lagna = ch["planets"]["Mars"].get("house") if ch.get("houses") else None
        # Simplified Papa Samyam: weighted malefics (Mars/Saturn/Rahu/Ketu/Sun) in sensitive houses 1,2,4,7,8,12 from Moon & Lagna
        weights = {"Mars": 1.0, "Saturn": 1.0, "Rahu": 0.75, "Ketu": 0.75, "Sun": 0.5}
        papa = 0.0
        for p, w in weights.items():
            ps = ch["planets"][p]["sign_id"]
            if (((ps - moon_s) % 12) + 1) in kuja_houses:
                papa += w
            if ch.get("houses") and ch["planets"][p].get("house") in kuja_houses:
                papa += w
        return {
            "from_lagna_house": from_lagna,
            "from_lagna_active": bool(from_lagna in kuja_houses) if from_lagna is not None else None,
            "from_moon_house": from_moon,
            "from_moon_active": from_moon in kuja_houses,
            "from_venus_house": from_venus,
            "from_venus_active": from_venus in kuja_houses,
            "papa_samyam": round(papa, 2),
        }

    m_refs_a = _manglik_refs(chart_a)
    m_refs_b = _manglik_refs(chart_b)
    papa_diff = round(abs(m_refs_a["papa_samyam"] - m_refs_b["papa_samyam"]), 2)
    papa_balance = (
        "Very balanced classical intensity between both charts."
        if papa_diff <= 1.5
        else "Moderate difference — clear boundaries and conflict-repair habits help balance styles."
        if papa_diff <= 3.0
        else "Noticeable intensity contrast — prioritize patience, cool-downs, and mutual empathy."
    )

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
            "gana_cancellation": gana_cancel,
            "kuja_a": kuja_a["severity"] if kuja_a else "None",
            "kuja_b": kuja_b["severity"] if kuja_b else "None",
            "kuja_a_cancellations": (kuja_a or {}).get("cancellations", []),
            "kuja_b_cancellations": (kuja_b or {}).get("cancellations", []),
            "kuja_balance": kuja_status,
            "manglik_refs_a": m_refs_a,
            "manglik_refs_b": m_refs_b,
            "papa_samyam_diff": papa_diff,
            "papa_samyam_note": papa_balance,
            "same_rajju": same_rajju,
            "vedha_present": is_vedha,
        },
        "disclaimer": "Compatibility scores reflect traditional Ashtakoota/Dashakoota lunar rules and should be viewed alongside communication, values, and mutual respect — never as a deterministic judgment.",
    }
