"""Vedic Compatibility / Kundali Milan engine.

Computes:
- North Indian Ashtakoota (36 Gunas) with classical Dosha & Bhanga cancellations
- Directional Bride/Groom role awareness (Tara, Stree Deergha, Mahendra, Vashya, Varna)
- South Indian Dashakoota (10 Poruthams) flagging the 5 Essential Poruthams, Rajju & Vedha
- Reconciled Kuja / Manglik Dosha audit across Lagna, Moon & Venus with explicit Bhanga rules
- Planet-by-planet Papa Samyam intensity audit
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .constants import NAKSHATRAS, NATURAL_ENEMIES, NATURAL_FRIENDS, SIGN_LORDS, SIGN_NAMES

# Varna hierarchy (0 lowest -> 3 highest per sign)
VARNA_RANK = {
    3: 3, 7: 3, 11: 3,   # Brahmin (Water)
    0: 2, 4: 2, 8: 2,    # Kshatriya (Fire)
    1: 1, 5: 1, 9: 1,    # Vaishya (Earth)
    2: 0, 6: 0, 10: 0,   # Shudra (Air)
}
VARNA_LABEL = {3: "Brahmin", 2: "Kshatriya", 1: "Vaishya", 0: "Shudra"}

ESSENTIAL_PORUTHAMS = {"Dina (Health)", "Gana (Temperament)", "Yoni (Intimacy)", "Rashi (Harmony)", "Rajju (Bond Strength)"}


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

VEDHA_PAIRS = {
    (0, 17), (1, 16), (2, 15), (3, 14), (4, 13), (5, 21), (6, 20), (7, 19),
    (8, 18), (9, 26), (10, 25), (11, 24), (12, 23), (13, 22),
}

KUJA_HOUSES = {1, 2, 4, 7, 8, 12}
PAPA_WEIGHTS = {"Mars": 1.0, "Saturn": 1.0, "Rahu": 0.75, "Ketu": 0.75, "Sun": 0.5}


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


def _yoni_polarity_label(n: Dict[str, Any]) -> str:
    gender_word = "Male Yoni" if n["yoni_gender"] == "M" else "Female Yoni"
    return f"{n['yoni']} · {gender_word}"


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


def _evaluate_chart_manglik(ch: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate Manglik (Kuja) placement across Lagna, Moon & Venus + explicit Bhanga pass/fail rules + Papa Samyam."""
    pls = ch["planets"]
    has_lagna = bool(ch.get("houses") and ch.get("meta", {}).get("birth_time_known", True))
    mars = pls["Mars"]
    mars_s = mars["sign_id"]
    moon_s = pls["Moon"]["sign_id"]
    ven_s = pls["Venus"]["sign_id"]
    jup_s = pls["Jupiter"]["sign_id"]

    from_lagna_h = mars.get("house") if has_lagna else None
    from_moon_h = ((mars_s - moon_s) % 12) + 1
    from_venus_h = ((mars_s - ven_s) % 12) + 1

    lagna_hit = bool(from_lagna_h in KUJA_HOUSES) if has_lagna else None
    moon_hit = from_moon_h in KUJA_HOUSES
    venus_hit = from_venus_h in KUJA_HOUSES

    any_active_raw = bool(lagna_hit) or moon_hit or venus_hit
    hit_refs: List[str] = []
    if lagna_hit:
        hit_refs.append(f"Lagna H{from_lagna_h}")
    if moon_hit:
        hit_refs.append(f"Moon H{from_moon_h}")
    if venus_hit:
        hit_refs.append(f"Venus H{from_venus_h}")

    # Deterministic classical Manglik Bhanga (cancellation) rules evaluated as explicit pass/fail rows
    jup_diff = ((mars_s - jup_s) % 12) + 1
    jup_aspect = jup_diff in (1, 5, 7, 9)
    own_or_exalt = mars_s in (0, 7, 9)
    sign_exc_hit = (
        (from_lagna_h == 2 and mars_s in (2, 5))
        or (from_lagna_h == 12 and mars_s in (1, 6))
        or (from_lagna_h == 4 and mars_s in (0, 7))
        or (from_lagna_h == 7 and mars_s in (3, 9))
        or (from_lagna_h == 8 and mars_s in (8, 11))
    ) if has_lagna else False
    # Leo/Aquarius Lagna classical exception (when known)
    asc_s = ch["houses"]["ascendant"]["sign_id"] if has_lagna else None
    lagna_exc = asc_s in (4, 10) if asc_s is not None else False
    # Saturn or benefics in 1/4/7/8/12 reducing intensity is shown separately in Papa Samyam
    moon_conj_venus = abs(((moon_s - mars_s) % 12)) == 0 and own_or_exalt

    bhanga_rules = [
        {"rule": "Mars in Own or Exalted Sign", "passed": own_or_exalt, "detail": f"Mars in {SIGN_NAMES[mars_s]}" + (" (own/exalted — Bhanga)" if own_or_exalt else " (not Aries/Scorpio/Capricorn)")},
        {"rule": "Jupiter Conjunction or Aspect on Mars", "passed": jup_aspect, "detail": f"Jupiter in {SIGN_NAMES[jup_s]}, Mars is H{jup_diff} from Jupiter" + (" (benefic aspect — Bhanga)" if jup_aspect else " (no direct aspect)")},
        {"rule": "Classical House–Sign Exception", "passed": sign_exc_hit, "detail": (f"Mars in H{from_lagna_h} {SIGN_NAMES[mars_s]}" + (" (classical exception met)" if sign_exc_hit else " (not met)")) if has_lagna else "Withheld — birth time unknown"},
        {"rule": "Leo / Aquarius Ascendant Exception", "passed": lagna_exc, "detail": (f"Ascendant is {SIGN_NAMES[asc_s]}" + (" (traditional exemption noted)" if lagna_exc else " (does not apply)")) if has_lagna else "Withheld — birth time unknown"},
    ]
    if moon_conj_venus:
        bhanga_rules.append({"rule": "Strong Moon–Mars Yoga", "passed": True, "detail": "Mars shares Moon's sign in own/exalted dignity"})

    is_cancelled = any_active_raw and any(r["passed"] for r in bhanga_rules)
    effective_active = any_active_raw and not is_cancelled

    # Classical severity label reconciled across ALL 3 references
    if not any_active_raw:
        status_label = "Not Active"
    elif is_cancelled:
        status_label = "Cancelled (Bhanga)"
    elif len(hit_refs) >= 3:
        status_label = "Active (3/3 refs)"
    elif len(hit_refs) == 2:
        status_label = "Active (2/3 refs)"
    else:
        status_label = "Active (Mild · 1/3 ref)"

    # Planet-by-planet Papa Samyam weights from Lagna, Moon & Venus
    papa_rows: List[Dict[str, Any]] = []
    total_lagna = 0.0
    total_moon = 0.0
    total_venus = 0.0
    for p, w in PAPA_WEIGHTS.items():
        ps = pls[p]["sign_id"]
        h_lag = pls[p].get("house") if has_lagna else None
        h_mo = ((ps - moon_s) % 12) + 1
        h_ve = ((ps - ven_s) % 12) + 1
        w_lag = w if (has_lagna and h_lag in KUJA_HOUSES) else 0.0
        w_mo = w if h_mo in KUJA_HOUSES else 0.0
        w_ve = w if h_ve in KUJA_HOUSES else 0.0
        total_lagna += w_lag
        total_moon += w_mo
        total_venus += w_ve
        papa_rows.append({
            "planet": p,
            "base_weight": w,
            "lagna_house": h_lag,
            "lagna_weight": w_lag,
            "moon_house": h_mo,
            "moon_weight": w_mo,
            "venus_house": h_ve,
            "venus_weight": w_ve,
            "row_total": round(w_lag + w_mo + w_ve, 2),
        })

    # Match existing comparable total across Lagna + Moon (plus Venus tracked explicitly!)
    papa_lm = round(total_lagna + total_moon, 2)
    papa_all3 = round(total_lagna + total_moon + total_venus, 2)

    return {
        "has_lagna": has_lagna,
        "from_lagna_house": from_lagna_h,
        "from_lagna_active": lagna_hit,
        "from_moon_house": from_moon_h,
        "from_moon_active": moon_hit,
        "from_venus_house": from_venus_h,
        "from_venus_active": venus_hit,
        "hit_refs": hit_refs,
        "any_active_raw": any_active_raw,
        "is_cancelled": is_cancelled,
        "effective_active": effective_active,
        "status_label": status_label,
        "bhanga_rules": bhanga_rules,
        "papa_samyam": papa_lm,
        "papa_samyam_lagna": round(total_lagna, 2),
        "papa_samyam_moon": round(total_moon, 2),
        "papa_samyam_venus": round(total_venus, 2),
        "papa_samyam_all3": papa_all3,
        "papa_rows": papa_rows,
    }


def _resolve_bride_direction(
    chart_a: Dict[str, Any],
    chart_b: Dict[str, Any],
    label_a: str,
    label_b: str,
    bride_is: Optional[str],
) -> tuple[str, bool, str]:
    """Return (bride_key 'a'|'b', auto_detected, source_note)."""
    if bride_is in ("a", "b"):
        return bride_is, False, "Manual directional role selected."
    ga = (chart_a.get("meta") or {}).get("gender", "unspecified")
    gb = (chart_b.get("meta") or {}).get("gender", "unspecified")
    if ga == "female" and gb == "male":
        return "a", True, f"Auto-detected from Birth Details ({label_a}: Female, {label_b}: Male)."
    if gb == "female" and ga == "male":
        return "b", True, f"Auto-detected from Birth Details ({label_b}: Female, {label_a}: Male)."
    if ga == "female" and gb == "unspecified":
        return "a", True, f"Auto-detected from {label_a}'s gender (Female)."
    if gb == "female" and ga == "unspecified":
        return "b", True, f"Auto-detected from {label_b}'s gender (Female)."
    if ga == "male" and gb == "unspecified":
        return "b", True, f"Auto-detected Groom from {label_a}'s gender (Male)."
    if gb == "male" and ga == "unspecified":
        return "a", True, f"Auto-detected Groom from {label_b}'s gender (Male)."
    return "b", False, "Genders unspecified or identical — defaulting Person B → Person A (toggle manually if needed)."


def compute_compatibility(
    chart_a: Dict[str, Any],
    chart_b: Dict[str, Any],
    label_a: str = "Partner A",
    label_b: str = "Partner B",
    bride_is: Optional[str] = None,  # "a" | "b" | None/"auto" — derives from genders when clear
) -> Dict[str, Any]:
    """Compute directional Ashtakoota (36 Gunas), Dashakoota (10 Poruthams), Manglik/Bhanga & Papa Samyam."""
    # Directional assignment for classical Bride -> Groom counts (Tara, Stree Deergha, Mahendra, Varna, Vashya)
    bride_key, bride_auto, bride_source_note = _resolve_bride_direction(chart_a, chart_b, label_a, label_b, bride_is)
    groom_key = "b" if bride_key == "a" else "a"
    ch_bride, ch_groom = (chart_a, chart_b) if bride_key == "a" else (chart_b, chart_a)
    lbl_bride, lbl_groom = (label_a, label_b) if bride_key == "a" else (label_b, label_a)

    m_a = chart_a["planets"]["Moon"]
    m_b = chart_b["planets"]["Moon"]
    m_br = ch_bride["planets"]["Moon"]
    m_gr = ch_groom["planets"]["Moon"]

    s_a, s_b = m_a["sign_id"], m_b["sign_id"]
    n_a, n_b = m_a["nakshatra_id"], m_b["nakshatra_id"]
    p_a, p_b = m_a["pada"], m_b["pada"]
    na, nb = NAKSHATRAS[n_a], NAKSHATRAS[n_b]
    la, lb = SIGN_LORDS[s_a], SIGN_LORDS[s_b]

    # Directional Bride/Groom refs for Varna, Tara, Mahendra, Stree Deergha
    s_br, s_gr = m_br["sign_id"], m_gr["sign_id"]
    n_br, n_gr = m_br["nakshatra_id"], m_gr["nakshatra_id"]

    # 1. Varna (1) — classically Groom Varna >= Bride Varna
    varna_pts = 1.0 if VARNA_RANK[s_gr] >= VARNA_RANK[s_br] else 0.0
    # 2. Vashya (2)
    vg_a, vg_b = _vashya_group(s_a), _vashya_group(s_b)
    vashya_pts = VASHYA_SCORE.get((vg_a, vg_b), VASHYA_SCORE.get((vg_b, vg_a), 1.0))
    # 3. Tara (3) — bidirectional
    t_bg = ((n_gr - n_br) % 27) % 9 + 1
    t_gb = ((n_br - n_gr) % 27) % 9 + 1
    bad_tara = {3, 5, 7}
    tara_pts = (1.5 if t_bg not in bad_tara else 0.0) + (1.5 if t_gb not in bad_tara else 0.0)
    # 4. Yoni (4)
    yoni_pts = float(_yoni_score(na["yoni"], nb["yoni"]))
    # 5. Graha Maitri (5)
    maitri_pts = _maitri_score(la, lb)
    # 6. Gana (6)
    gana_pts = float(GANA_MATRIX[(na["gana"], nb["gana"])])
    gana_cancel: Optional[str] = None
    if gana_pts <= 1 and maitri_pts >= 4.0:
        gana_cancel = f"Gana tension mitigated: Moon sign lords ({la} & {lb}) are natural friends (Maitri {maitri_pts}/5)."
    # 7. Bhakoot (7)
    r_diff = ((s_gr - s_br) % 12) + 1
    r_rev = ((14 - r_diff) % 12) or 12
    bad_bhakoot = {2, 12, 5, 9, 6, 8}
    bhakoot_pts = 0.0 if r_diff in bad_bhakoot else 7.0
    bhakoot_cancel: Optional[str] = None
    if bhakoot_pts == 0.0:
        if la == lb:
            bhakoot_cancel = f"Cancelled: both Moon signs share the same ruler ({la})."
        elif maitri_pts >= 4.0:
            bhakoot_cancel = f"Cancelled: Moon sign rulers ({la} & {lb}) are natural friends."
        elif s_a == s_b:
            bhakoot_cancel = "Cancelled: same Moon sign."
    # 8. Nadi (8)
    nadi_pts = 0.0 if na["nadi"] == nb["nadi"] else 8.0
    nadi_cancel: Optional[str] = None
    if nadi_pts == 0.0:
        if s_a == s_b and n_a != n_b:
            nadi_cancel = "Classical exception met: same Moon sign, different Nakshatra."
        elif n_a == n_b and s_a != s_b:
            nadi_cancel = "Classical exception met: same Nakshatra, different Moon sign."
        elif n_a == n_b and p_a != p_b:
            nadi_cancel = "Classical exception met: same Nakshatra, different Pada."
        elif maitri_pts >= 5.0 and bhakoot_pts == 7.0 and gana_pts >= 5.0:
            nadi_cancel = "Partial mitigation noted in later texts: strong Maitri, Bhakoot, and Gana."

    def _koota_status(pts: float, max_pts: float, cancelled: Optional[str] = None) -> str:
        if cancelled:
            return "Cancelled"
        ratio = pts / max(1.0, max_pts)
        if ratio >= 0.75:
            return "Strong"
        if ratio >= 0.45:
            return "Moderate"
        return "Friction / Review"

    ashtakoota = [
        {
            "koota": "Varna", "max": 1, "score": varna_pts,
            "a": f"{SIGN_NAMES[s_a]} ({VARNA_LABEL[VARNA_RANK[s_a]]})",
            "b": f"{SIGN_NAMES[s_b]} ({VARNA_LABEL[VARNA_RANK[s_b]]})",
            "note": f"Directional ({lbl_bride} → {lbl_groom})",
            "pillar": "Values & Orientation",
            "status": _koota_status(varna_pts, 1),
            "plain_meaning": "Traditional classification of temperament and approach to duty/learning; classically favors Groom Varna ≥ Bride Varna.",
            "interpretation": (
                f"{lbl_groom}'s Varna meets or exceeds {lbl_bride}'s under classical directional scoring."
                if varna_pts >= 1.0
                else f"Under classical directional scoring ({lbl_bride} → {lbl_groom}), roles reflect complementary priorities rather than hierarchy."
            ),
            "action_tip": "Align explicitly on ambition, responsibilities, and mutual respect rather than traditional role assumptions.",
        },
        {
            "koota": "Vashya", "max": 2, "score": vashya_pts,
            "a": vg_a, "b": vg_b,
            "note": "Mutual adaptability & influence",
            "pillar": "Adaptability & Influence",
            "status": _koota_status(vashya_pts, 2),
            "plain_meaning": "Evaluates ease of mutual compromise, responsiveness, and natural balance of influence.",
            "interpretation": (
                f"Balanced Vashya pairing ({vg_a} × {vg_b}), indicating smooth give-and-take."
                if vashya_pts >= 1.5
                else f"Mixed Vashya pairing ({vg_a} × {vg_b}). North Indian Ashtakoota assigns {vashya_pts}/2 (Moderate), while South Indian Dashakoota counts ≥1.0 as Supportive."
            ),
            "rule_diff_note": (
                "North vs. South rule note: South Indian Dashakoota treats Vashya ≥ 1.0 as a pass (Supportive), whereas Ashtakoota awards partial points (1/2 = Moderate)."
                if vashya_pts == 1.0 else None
            ),
            "action_tip": "Rotate leadership on decisions so influence remains reciprocal and balanced.",
        },
        {
            "koota": "Tara", "max": 3, "score": tara_pts,
            "a": na["name"], "b": nb["name"],
            "note": f"Tara counts ({lbl_bride}→{lbl_groom}: {t_bg}, rev: {t_gb})",
            "pillar": "Emotional & Daily Rhythm",
            "status": _koota_status(tara_pts, 3),
            "plain_meaning": "Measures whether birth-star cycles support day-to-day ease, well-being, and mutual timing.",
            "interpretation": (
                f"Both directions ({t_bg} and {t_gb}) fall outside challenging Taras (3, 5, 7)."
                if tara_pts >= 3.0
                else f"Asymmetric Tara rhythm ({lbl_bride}→{lbl_groom}: {t_bg}, reverse: {t_gb}) — one partner experiences stronger intuitive ease than the other."
                if tara_pts >= 1.5
                else f"Both counts ({t_bg} / {t_gb}) land on Vipat/Pratyari/Naidhana Taras — steady routines reduce unnecessary stress."
            ),
            "action_tip": "Account for differing stress bandwidths before discussing high-stakes decisions.",
        },
        {
            "koota": "Yoni", "max": 4, "score": yoni_pts,
            "a": _yoni_polarity_label(na), "b": _yoni_polarity_label(nb),
            "note": "Symbolic animal archetype & polarity",
            "pillar": "Closeness & Instinct",
            "status": _koota_status(yoni_pts, 4),
            "plain_meaning": "Symbolic animal pairing reflecting instinctive compatibility and intimacy. Male/Female Yoni labels denote ancient star symbolism — NOT human gender.",
            "interpretation": (
                f"Compatible Yoni archetypes ({na['yoni']} × {nb['yoni']}) suggest natural ease and physical comfort."
                if yoni_pts >= 3
                else f"Neutral-to-friendly Yoni pairing ({na['yoni']} × {nb['yoni']}); closeness grows steadily through trust."
                if yoni_pts >= 2
                else f"Contrasting Yoni archetypes ({na['yoni']} × {nb['yoni']}), indicating different pacing around affection and closeness."
            ),
            "yoni_gender_note": (
                (
                    f"Regional note: {lbl_bride}'s symbolic polarity is {'Male' if ch_bride_n['yoni_gender'] == 'M' else 'Female'} Yoni and "
                    f"{lbl_groom}'s is {'Male' if ch_groom_n['yoni_gender'] == 'M' else 'Female'} Yoni. "
                    + (
                        "Some traditional regional texts consider Female Yoni (Bride) × Male Yoni (Groom) classically complementary."
                        if ch_bride_n["yoni_gender"] == "F" and ch_groom_n["yoni_gender"] == "M"
                        else "Standard 0–4 animal-compatibility scoring applies identically regardless of symbolic polarity alignment."
                    )
                )
                if ((ch_bride_n := NAKSHATRAS[n_br]) and (ch_groom_n := NAKSHATRAS[n_gr]))
                else ""
            ),
            "action_tip": "Communicate affection preferences and personal space needs directly.",
        },
        {
            "koota": "Graha Maitri", "max": 5, "score": maitri_pts,
            "a": f"{la} ({SIGN_NAMES[s_a]})", "b": f"{lb} ({SIGN_NAMES[s_b]})",
            "note": "Moon-lord natural friendship",
            "pillar": "Mental & Friendship",
            "status": _koota_status(maitri_pts, 5),
            "plain_meaning": "Evaluates friendship between the rulers of both Moon signs — a primary classical indicator of mental rapport.",
            "interpretation": (
                f"Moon rulers {la} & {lb} are natural friends, supporting instinctive understanding."
                if maitri_pts >= 4.0
                else f"Moon rulers {la} & {lb} are neutral — steady communication sustains harmony."
                if maitri_pts >= 3.0
                else f"Moon rulers {la} & {lb} are naturally inimical ({maitri_pts}/5) — reasoning styles differ noticeably, raising the risk of misread tone."
            ),
            "action_tip": "Verify assumptions aloud during disagreements rather than assuming identical intent.",
        },
        {
            "koota": "Gana", "max": 6, "score": gana_pts,
            "a": na["gana"], "b": nb["gana"],
            "note": gana_cancel or "Core temperament match",
            "pillar": "Emotional Temperament",
            "status": _koota_status(gana_pts, 6, gana_cancel),
            "plain_meaning": "Compares reactive temperament: Deva (harmonizing), Manushya (pragmatic), Rakshasa (assertive/direct).",
            "interpretation": gana_cancel or (
                f"Aligned temperament groups ({na['gana']} × {nb['gana']}) keep conflict patterns predictable."
                if gana_pts >= 5
                else f"Contrasting reaction styles ({na['gana']} × {nb['gana']}) — differences in intensity and sensitivity require deliberate patience."
            ),
            "action_tip": "Establish a mutual cool-down protocol whenever discussions escalate.",
        },
        {
            "koota": "Bhakoot", "max": 7, "score": bhakoot_pts,
            "a": SIGN_NAMES[s_a], "b": SIGN_NAMES[s_b],
            "note": bhakoot_cancel or f"Rashi axis {r_diff}/{r_rev}",
            "pillar": "Emotional & Household Flow",
            "status": _koota_status(bhakoot_pts, 7, bhakoot_cancel),
            "plain_meaning": "Evaluates the sign distance between both Moons, reflecting emotional continuity and household rhythm.",
            "interpretation": bhakoot_cancel or (
                f"{SIGN_NAMES[s_a]} × {SIGN_NAMES[s_b]} form a constructive {r_diff}/{r_rev} lunar axis supporting long-term flow."
                if bhakoot_pts == 7.0
                else f"Lunar axis {r_diff}/{r_rev} indicates divergent emotional priorities; explicit agreements help bridge friction."
            ),
            "action_tip": "Clarify daily household rhythms, financial habits, and family boundaries early.",
        },
        {
            "koota": "Nadi", "max": 8, "score": nadi_pts,
            "a": na["nadi"], "b": nb["nadi"],
            "note": nadi_cancel or "Classical constitutional balance",
            "pillar": "Constitutional Balance",
            "status": _koota_status(nadi_pts, 8, nadi_cancel),
            "plain_meaning": "Traditional classification (Adi / Madhya / Antya). Treat strictly as cultural symbolism — NOT scientific or medical evidence.",
            "interpretation": nadi_cancel or (
                f"Complementary Nadis ({na['nadi']} × {nb['nadi']}), favored classically."
                if nadi_pts == 8.0
                else f"Same Nadi ({na['nadi']}). Review classical exceptions and D9 strength; this is not a medical diagnosis."
            ),
            "action_tip": "Base health and family-planning decisions strictly on licensed medical advice.",
        },
    ]
    total_score = sum(k["score"] for k in ashtakoota)

    # South Indian Dashakoota (10 Poruthams) — directional from Bride -> Groom
    dist_nak = ((n_gr - n_br) % 27) + 1
    is_vedha = tuple(sorted([n_a, n_b])) in {tuple(sorted(p)) for p in VEDHA_PAIRS}
    same_rajju = na["rajju"] == nb["rajju"]
    dashakoota_raw = [
        ("Dina (Health)", t_bg not in bad_tara, f"Tara count {lbl_bride}→{lbl_groom}: {t_bg}", "Measures day-to-day vitality and smooth adjustment using the lunar star count from Bride to Groom."),
        ("Gana (Temperament)", gana_pts >= 5, f"{na['gana']} × {nb['gana']}", "Compares emotional reaction style across Deva, Manushya, and Rakshasa archetypes."),
        ("Mahendra (Prosperity)", dist_nak in (4, 7, 10, 13, 16, 19, 22, 25), f"Star distance {dist_nak} ({lbl_bride}→{lbl_groom})", "Traditional marker for shared growth, continuity, and mutual support over time."),
        ("Stree Deergha (Longevity)", dist_nak >= 13, f"Distance {dist_nak} (≥13 favored)", "Assesses sustained harmony when Groom's star sits at least 13 mansions ahead of Bride's star."),
        ("Yoni (Intimacy)", yoni_pts >= 2, f"{na['yoni']} × {nb['yoni']}", "Evaluates instinctive ease using classical symbolic animal pairings (≥2/4 passes in Dashakoota)."),
        ("Rashi (Harmony)", bhakoot_pts == 7.0 or bool(bhakoot_cancel), f"{SIGN_NAMES[s_a]} × {SIGN_NAMES[s_b]} ({r_diff}/{r_rev})", "Checks compatibility of the Moon-sign axis; cancelled Bhakoot passes here."),
        ("Rashyadhipati (Friendship)", maitri_pts >= 3.0, f"{la} × {lb} (Maitri {maitri_pts}/5)", "Checks whether Moon-sign lords are friendly or neutral (≥3/5 passes in South Indian tradition)."),
        ("Vashya (Magnetism)", vashya_pts >= 1.0, f"{vg_a} × {vg_b} (Ashtakoota {vashya_pts}/2)", "Evaluates adaptability; South Indian tradition passes ≥1.0 even where North Indian shows 1/2 Moderate."),
        ("Rajju (Bond Strength)", not same_rajju, f"{na['rajju']} × {nb['rajju']}" + (" (Same Rajju)" if same_rajju else " (Different Rajju)"), "One of the five core South Indian checks examining distinct lunar-bond groupings."),
        ("Vedha (Obstruction Check)", not is_vedha, "Vedha pair present" if is_vedha else "No Vedha obstruction", "Checks for classically paired stars considered mutually obstructing in Muhurta/Milan."),
    ]
    dashakoota = [
        {
            "name": name,
            "match": ok,
            "essential": name in ESSENTIAL_PORUTHAMS,
            "detail": detail,
            "explanation": expl,
        }
        for name, ok, detail, expl in dashakoota_raw
    ]

    # Reconciled Kuja / Manglik + Explicit Bhanga + Papa Samyam across BOTH charts!
    m_refs_a = _evaluate_chart_manglik(chart_a)
    m_refs_b = _evaluate_chart_manglik(chart_b)
    papa_diff = round(abs(m_refs_a["papa_samyam"] - m_refs_b["papa_samyam"]), 2)
    papa_balance = (
        "Balanced classical intensity across both charts."
        if papa_diff <= 1.5
        else "Moderate intensity differential — explicit conflict-repair habits help stabilize pacing."
        if papa_diff <= 3.0
        else "Notable intensity contrast — prioritize patience, clear boundaries, and structured cooling-off."
    )

    eff_a = m_refs_a["effective_active"]
    eff_b = m_refs_b["effective_active"]
    raw_a = m_refs_a["any_active_raw"]
    raw_b = m_refs_b["any_active_raw"]

    # Reconcile summary strictly against the SAME Lagna / Moon / Venus matrix rendered in the table!
    if eff_a and eff_b:
        kuja_status = (
            f"Both {label_a} ({', '.join(m_refs_a['hit_refs'])}) and {label_b} ({', '.join(m_refs_b['hit_refs'])}) show uncancelled Mars placements — "
            "traditionally considered mutually balanced (Samasaptaka / mutual cancellation)."
        )
        mutual_cancelled = True
    elif not raw_a and not raw_b:
        kuja_status = "Neither chart shows Mars in classical Kuja houses (1, 2, 4, 7, 8, 12) from Lagna, Moon, or Venus."
        mutual_cancelled = False
    elif not eff_a and not eff_b:
        kuja_status = (
            f"Raw placements exist ({label_a}: {', '.join(m_refs_a['hit_refs']) or 'none'}; "
            f"{label_b}: {', '.join(m_refs_b['hit_refs']) or 'none'}), but classical Bhanga cancellations apply on both sides."
        )
        mutual_cancelled = True
    else:
        act_lbl = label_a if eff_a else label_b
        act_refs = ", ".join(m_refs_a["hit_refs"] if eff_a else m_refs_b["hit_refs"])
        other_lbl = label_b if eff_a else label_a
        other_raw = m_refs_b["hit_refs"] if eff_a else m_refs_a["hit_refs"]
        other_note = (
            f" ({other_lbl} also has raw {', '.join(other_raw)}, mitigated by Bhanga)"
            if other_raw else f" ({other_lbl} shows none across active references)"
        )
        kuja_status = (
            f"{act_lbl} has an uncancelled Mars placement ({act_refs}){other_note}. "
            "Review Papa Samyam differential, Venus dignity, and communication habits rather than relying on one label."
        )
        mutual_cancelled = False

    verdict = (
        "Strong Alignment" if total_score >= 28
        else "Good Compatibility" if total_score >= 21
        else "Balanced (Review Key Differences)" if total_score >= 18
        else "Requires Careful Review"
    )

    return {
        "labels": {"a": label_a, "b": label_b},
        "directional_roles": {
            "bride_is": bride_key,
            "bride_label": lbl_bride,
            "groom_label": lbl_groom,
            "auto_detected": bride_auto,
            "source_note": bride_source_note,
            "note": f"Directional Kootas (Varna, Tara/Dina, Mahendra, Stree Deergha) count from {lbl_bride} (Bride) → {lbl_groom} (Groom). {bride_source_note}",
        },
        "total_score": round(total_score, 1),
        "max_score": 36,
        "verdict": verdict,
        "ashtakoota": ashtakoota,
        "dashakoota": dashakoota,
        "poruthams_matched": sum(1 for d in dashakoota if d["match"]),
        "essential_poruthams_matched": sum(1 for d in dashakoota if d["essential"] and d["match"]),
        "dosha_summary": {
            "nadi_dosha": nadi_pts == 0.0,
            "nadi_cancellation": nadi_cancel,
            "bhakoot_dosha": bhakoot_pts == 0.0,
            "bhakoot_cancellation": bhakoot_cancel,
            "gana_cancellation": gana_cancel,
            "kuja_a": m_refs_a["status_label"],
            "kuja_b": m_refs_b["status_label"],
            "kuja_a_cancellations": [r["detail"] for r in m_refs_a["bhanga_rules"] if r["passed"]],
            "kuja_b_cancellations": [r["detail"] for r in m_refs_b["bhanga_rules"] if r["passed"]],
            "kuja_mutual_cancelled": mutual_cancelled,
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
