"""Enhanced Synastry Studio (Romance / Co-Founder / Friendship) & Guided Chart Q&A Engine.

All deterministic calculations delegate to `matching.py` and `relationship_engine.py`.
Zero LLM math; respects Reading Depth (`plain | balanced | scholar`), directional `bride_is`,
unknown birth time honesty guards, and true non-romance lens adaptation.
"""

from __future__ import annotations

from typing import Any, Dict, List

from .constants import PLANET_META, SEVEN_PLANETS, SIGN_LORDS, SIGN_NAMES, SIGNS
from .matching import compute_compatibility
from .relationship_engine import (
    ALL_PLANETS,
    FOCUS_PLANETS,
    _build_overlay_list,
    _composite_midpoints,
    _compute_degree_aspects,
    _compute_vedic_drishti_links,
    _detect_interchart_yogas,
    _dynamic_conversations,
    _five_year_dasha_sync,
    _jaimini_and_d9_deep,
    _mutual_impact_matrix,
    _planet_profile_card,
    _tara_bala_cross_check,
)


def _lens_label(mode: str) -> str:
    return {"romance": "Romance", "business": "Co-Founder", "friendship": "Friendship"}.get(mode, "Romance")


def _build_relationship_dimensions(
    mode: str,
    koota_map: Dict[str, float],
    degree_aspects: List[Dict[str, Any]],
    d9_check: Dict[str, Any],
    papa_diff: float,
    tara_bala: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """6 calm ease indices (32..96) with transparent score drivers explaining every point."""
    clamp = lambda v: int(round(max(32, min(96, v))))

    def _aspect_drivers(target_set: set[str]) -> tuple[int, List[Dict[str, Any]]]:
        hits = [a for a in degree_aspects if {a["planet_a"], a["planet_b"]} & target_set]
        h = [a for a in hits if a["nature"] == "harmony"]
        t = [a for a in hits if a["nature"] == "tension"]
        delta = max(-14, min(18, len(h) * 4 - len(t) * 2))
        drivers: List[Dict[str, Any]] = []
        for a in h[:2]:
            drivers.append({"label": f"{a['planet_a']}–{a['planet_b']} {a['aspect'].split()[0]} ({a['orb_str']})", "impact": "+4", "polarity": "positive"})
        for a in t[:2]:
            drivers.append({"label": f"{a['planet_a']}–{a['planet_b']} {a['aspect'].split()[0]} ({a['orb_str']})", "impact": "-2", "polarity": "challenge"})
        return delta, drivers

    d_moon, drv_moon = _aspect_drivers({"Moon"})
    d_merc, drv_merc = _aspect_drivers({"Mercury"})
    d_chem, drv_chem = _aspect_drivers({"Venus", "Mars"} if mode == "romance" else {"Mars", "Mercury", "Jupiter"})
    d_val, drv_val = _aspect_drivers({"Jupiter", "Sun"})
    d_conf, drv_conf = _aspect_drivers({"Saturn", "Mars"})
    d_prac, drv_prac = _aspect_drivers({"Saturn", "Moon"} if mode == "romance" else {"Saturn", "Mercury"})

    if mode == "romance":
        return [
            {
                "id": "emotional",
                "label": "Emotional Safety",
                "score": clamp(48 + (koota_map["Tara"] / 3) * 18 + (koota_map["Bhakoot"] / 7) * 16 + d_moon),
                "note": "Moon-to-Moon axis, Tara rhythm & empathy links.",
                "drivers": [
                    {"label": f"Tara rhythm ({koota_map['Tara']}/3)", "impact": f"+{round((koota_map['Tara'] / 3) * 18)}", "polarity": "positive" if koota_map["Tara"] >= 1.5 else "challenge"},
                    {"label": f"Bhakoot lunar axis ({koota_map['Bhakoot']}/7)", "impact": f"+{round((koota_map['Bhakoot'] / 7) * 16)}", "polarity": "positive" if koota_map["Bhakoot"] >= 7 else "challenge"},
                    *drv_moon,
                ],
            },
            {
                "id": "communication",
                "label": "Communication & Rapport",
                "score": clamp(46 + (koota_map["Graha Maitri"] / 5) * 26 + d_merc),
                "note": "Graha Maitri Moon-lord friendship & Mercury aspect flow.",
                "drivers": [
                    {"label": f"Graha Maitri ({koota_map['Graha Maitri']}/5)", "impact": f"+{round((koota_map['Graha Maitri'] / 5) * 26)}", "polarity": "positive" if koota_map["Graha Maitri"] >= 3 else "challenge"},
                    *drv_merc,
                ],
            },
            {
                "id": "chemistry",
                "label": "Chemistry & Warmth",
                "score": clamp(45 + (koota_map["Yoni"] / 4) * 22 + (koota_map["Vashya"] / 2) * 12 + d_chem),
                "note": "Symbolic Yoni comfort, Vashya balance & Venus/Mars links.",
                "drivers": [
                    {"label": f"Yoni archetype ({koota_map['Yoni']}/4)", "impact": f"+{round((koota_map['Yoni'] / 4) * 22)}", "polarity": "positive" if koota_map["Yoni"] >= 2 else "challenge"},
                    {"label": f"Vashya adaptability ({koota_map['Vashya']}/2)", "impact": f"+{round((koota_map['Vashya'] / 2) * 12)}", "polarity": "positive" if koota_map["Vashya"] >= 1 else "challenge"},
                    *drv_chem,
                ],
            },
            {
                "id": "values",
                "label": "Shared Values & Vision",
                "score": clamp(50 + koota_map["Varna"] * 12 + (10 if d9_check.get("jupiter_harmony") else 0) + d_val),
                "note": "Jupiter alignment, long-term principles & Varna.",
                "drivers": [
                    {"label": f"Varna orientation ({koota_map['Varna']}/1)", "impact": f"+{round(koota_map['Varna'] * 12)}", "polarity": "positive" if koota_map["Varna"] >= 1 else "neutral"},
                    {"label": "D9 Jupiter harmony" if d9_check.get("jupiter_harmony") else "D9 Jupiter contrast", "impact": "+10" if d9_check.get("jupiter_harmony") else "+0", "polarity": "positive" if d9_check.get("jupiter_harmony") else "neutral"},
                    *drv_val,
                ],
            },
            {
                "id": "conflict",
                "label": "Conflict Repair & Patience",
                "score": clamp(48 + (koota_map["Gana"] / 6) * 22 + (10 if papa_diff <= 1.5 else 0) + d_conf),
                "note": "Gana temperament, Papa Samyam balance & Saturn/Mars pacing.",
                "drivers": [
                    {"label": f"Gana temperament ({koota_map['Gana']}/6)", "impact": f"+{round((koota_map['Gana'] / 6) * 22)}", "polarity": "positive" if koota_map["Gana"] >= 5 else "challenge"},
                    {"label": f"Papa Samyam diff ({papa_diff})", "impact": "+10" if papa_diff <= 1.5 else "+0", "polarity": "positive" if papa_diff <= 1.5 else "challenge"},
                    *drv_conf,
                ],
            },
            {
                "id": "practical",
                "label": "Home & Daily Teamwork",
                "score": clamp(50 + (koota_map["Bhakoot"] / 7) * 16 + (10 if d9_check.get("venus_mars_harmony") else 0) + d_prac),
                "note": "Household rhythm, Saturn reliability & D9 depth.",
                "drivers": [
                    {"label": f"Bhakoot rhythm ({koota_map['Bhakoot']}/7)", "impact": f"+{round((koota_map['Bhakoot'] / 7) * 16)}", "polarity": "positive" if koota_map["Bhakoot"] >= 7 else "challenge"},
                    {"label": "D9 Venus/Mars harmony" if d9_check.get("venus_mars_harmony") else "D9 requires active balance", "impact": "+10" if d9_check.get("venus_mars_harmony") else "+0", "polarity": "positive" if d9_check.get("venus_mars_harmony") else "neutral"},
                    *drv_prac,
                ],
            },
        ]

    # Non-romance modes: suppress romance/marriage jargon (Yoni, Kuja, D9 Venus/7th house!)
    tb_pts = (12 if tara_bala["a_to_b"]["supportive"] else 0) + (12 if tara_bala["b_to_a"]["supportive"] else 0)
    is_biz = mode == "business"
    return [
        {
            "id": "communication",
            "label": "Strategic Dialogue" if is_biz else "Conversation & Ease",
            "score": clamp(48 + (koota_map["Graha Maitri"] / 5) * 26 + d_merc),
            "note": "Moon-lord rapport & Mercury decision flow.",
            "drivers": [
                {"label": f"Lunar ruler rapport ({koota_map['Graha Maitri']}/5)", "impact": f"+{round((koota_map['Graha Maitri'] / 5) * 26)}", "polarity": "positive" if koota_map["Graha Maitri"] >= 3 else "challenge"},
                *drv_merc,
            ],
        },
        {
            "id": "execution",
            "label": "Execution & Reliability" if is_biz else "Consistency & Follow-Through",
            "score": clamp(50 + (koota_map["Gana"] / 6) * 20 + (10 if papa_diff <= 1.5 else 0) + d_prac),
            "note": "Saturn accountability, pacing alignment & temperament balance.",
            "drivers": [
                {"label": f"Temperament match ({koota_map['Gana']}/6)", "impact": f"+{round((koota_map['Gana'] / 6) * 20)}", "polarity": "positive" if koota_map["Gana"] >= 5 else "challenge"},
                {"label": f"Intensity balance (diff {papa_diff})", "impact": "+10" if papa_diff <= 1.5 else "+0", "polarity": "positive" if papa_diff <= 1.5 else "challenge"},
                *drv_prac,
            ],
        },
        {
            "id": "momentum",
            "label": "Creative Energy & Pace" if is_biz else "Shared Fun & Vitality",
            "score": clamp(48 + tb_pts + d_chem),
            "note": "Bidirectional lunar cycle support & Mars/Jupiter/Mercury links.",
            "drivers": [
                {"label": f"Tara-Bala rhythm (A→B {tara_bala['a_to_b']['name']} / B→A {tara_bala['b_to_a']['name']})", "impact": f"+{tb_pts}", "polarity": "positive" if tb_pts >= 12 else "challenge"},
                *drv_chem,
            ],
        },
        {
            "id": "values",
            "label": "Shared Mission & Ethics" if is_biz else "Shared Values & Outlook",
            "score": clamp(52 + koota_map["Varna"] * 12 + d_val),
            "note": "Jupiter/Sun alignment across ethics, vision, and long-term direction.",
            "drivers": [
                {"label": f"Value orientation ({koota_map['Varna']}/1)", "impact": f"+{round(koota_map['Varna'] * 12)}", "polarity": "positive" if koota_map["Varna"] >= 1 else "neutral"},
                *drv_val,
            ],
        },
        {
            "id": "conflict",
            "label": "Governance & Conflict Repair" if is_biz else "Boundary Respect & Patience",
            "score": clamp(48 + (koota_map["Gana"] / 6) * 22 + d_conf),
            "note": "How differences in speed, ego, and authority resolve under pressure.",
            "drivers": [
                {"label": f"Temperament stability ({koota_map['Gana']}/6)", "impact": f"+{round((koota_map['Gana'] / 6) * 22)}", "polarity": "positive" if koota_map["Gana"] >= 5 else "challenge"},
                *drv_conf,
            ],
        },
        {
            "id": "emotional",
            "label": "Psychological Safety & Trust" if is_biz else "Emotional Trust & Loyalty",
            "score": clamp(50 + (koota_map["Bhakoot"] / 7) * 16 + d_moon),
            "note": "Moon-to-Moon rapport supporting candor and mutual dependability.",
            "drivers": [
                {"label": f"Moon-sign axis ({koota_map['Bhakoot']}/7)", "impact": f"+{round((koota_map['Bhakoot'] / 7) * 16)}", "polarity": "positive" if koota_map["Bhakoot"] >= 7 else "challenge"},
                *drv_moon,
            ],
        },
    ]


def compute_synastry(
    chart_a: Dict[str, Any],
    chart_b: Dict[str, Any],
    label_a: str = "Person A",
    label_b: str = "Person B",
    mode: str = "romance",
    bride_is: str | None = None,
    reading_depth: str = "balanced",
) -> Dict[str, Any]:
    """Compute complete Ashtakoota + Dashakoota + Mutual Impact + Cross-Chart Yogas + Dual Aspects + Dasha Sync."""
    clean_mode = mode if mode in ("romance", "business", "friendship") else "romance"
    clean_depth = reading_depth if reading_depth in ("plain", "balanced", "scholar") else "balanced"

    base = compute_compatibility(chart_a, chart_b, label_a=label_a, label_b=label_b, bride_is=bride_is)
    koota_map = {k["koota"]: k["score"] for k in base["ashtakoota"]}
    papa_diff = float(base["dosha_summary"]["papa_samyam_diff"])

    degree_aspects, harmony_count, friction_count = _compute_degree_aspects(chart_a, chart_b)
    vedic_drishti = _compute_vedic_drishti_links(chart_a, chart_b)
    d9_check, jaimini_mirror = _jaimini_and_d9_deep(chart_a, chart_b, label_a, label_b)

    overlays_b_in_a = _build_overlay_list(chart_b, chart_a, label_b, label_a, clean_depth, clean_mode)
    overlays_a_in_b = _build_overlay_list(chart_a, chart_b, label_a, label_b, clean_depth, clean_mode)

    interchart_yogas = _detect_interchart_yogas(chart_a, chart_b, label_a, label_b, degree_aspects, koota_map, clean_mode)
    mutual_impact = _mutual_impact_matrix(
        chart_a, chart_b, label_a, label_b,
        overlays_b_in_a, overlays_a_in_b,
        degree_aspects, koota_map, d9_check, papa_diff, clean_mode,
    )
    tara_bala = _tara_bala_cross_check(chart_a, chart_b)
    composite_midpoints = _composite_midpoints(chart_a, chart_b)
    dasha_sync = _five_year_dasha_sync(chart_a, chart_b, label_a, label_b)
    relationship_dimensions = _build_relationship_dimensions(clean_mode, koota_map, degree_aspects, d9_check, papa_diff, tara_bala)
    conversation_starters = _dynamic_conversations(degree_aspects, base["ashtakoota"], clean_mode)

    # Mature, dignified editorial copy — strictly balanced between strengths & real friction
    strong_kootas = [k["koota"] for k in base["ashtakoota"] if k["score"] / k["max"] >= 0.7]
    weak_kootas = [k["koota"] for k in base["ashtakoota"] if k["score"] / k["max"] <= 0.25]
    pos_yogas = [y["name"] for y in interchart_yogas if y["polarity"] == "Positive"]
    chal_yogas = [y["name"] for y in interchart_yogas if y["polarity"] == "Challenging"]

    if clean_mode == "business":
        click = (
            f"{harmony_count} supportive inter-chart links"
            + (f" including {', '.join(pos_yogas[:2])}" if pos_yogas else "")
            + f", anchored by complementary temperament markers ({', '.join(strong_kootas[:2]) or 'balanced lunar lords'})."
        )
        patience = (
            f"{friction_count} square/opposition aspects create decision-style tension"
            + (f" ({', '.join(chal_yogas[:2])})" if chal_yogas else "")
            + ". Define clear authority and risk ceilings upfront rather than leaving ownership implicit."
        )
        thrive = (
            "Document equity vesting, decision tie-breakers, and exit protocols early. "
            "Pair analytical/structural strengths (Mercury/Saturn) with strategic/expansion roles (Jupiter/Sun)."
        )
    elif clean_mode == "friendship":
        click = (
            f"{harmony_count} supportive planetary links"
            + (f" ({', '.join(pos_yogas[:2])})" if pos_yogas else "")
            + " reinforce natural camaraderie, perspective sharing, and trust over time."
        )
        patience = (
            f"{friction_count} friction aspects"
            + (f" (notably {', '.join(chal_yogas[:2])})" if chal_yogas else "")
            + " point to differing communication speeds or emotional bandwidth under pressure."
        )
        thrive = (
            "Maintain straightforward check-ins, respect personal recovery time when workloads spike, "
            "and avoid assuming identical reactions to stress."
        )
    else:
        click = (
            f"Lunar harmony stands out in {', '.join(strong_kootas[:3]) or 'Graha Maitri & Tara'}, paired with "
            f"{harmony_count} supportive cross-chart aspects"
            + (f" and {', '.join(pos_yogas[:2])}." if pos_yogas else ".")
        )
        patience = (
            (f"Review friction in {', '.join(weak_kootas[:2])} alongside " if weak_kootas else "")
            + f"{friction_count} tense aspects"
            + (f" ({', '.join(chal_yogas[:2])})" if chal_yogas else "")
            + f". {base['dosha_summary']['kuja_balance']}"
        )
        thrive = (
            "Schedule uninterrupted weekly alignment conversations, honor distinct emotional pacing, "
            "and weigh cancellations, D9 depth, and real-world communication habits ahead of any single Koota score."
        )

    has_asc_a = bool(chart_a.get("houses") and chart_a.get("meta", {}).get("birth_time_known", True))
    has_asc_b = bool(chart_b.get("houses") and chart_b.get("meta", {}).get("birth_time_known", True))

    return {
        **base,
        "mode": clean_mode,
        "mode_label": _lens_label(clean_mode),
        "reading_depth": clean_depth,
        "profiles": {
            "a": _planet_profile_card(chart_a, label_a),
            "b": _planet_profile_card(chart_b, label_b),
        },
        "d9_check": d9_check,
        "relationship_dimensions": relationship_dimensions,
        "house_overlays": {
            "b_in_a": overlays_b_in_a,
            "a_in_b": overlays_a_in_b,
        },
        "interchart_yogas": interchart_yogas,
        "mutual_impact": mutual_impact,
        "tara_bala": tara_bala,
        "composite_midpoints": composite_midpoints,
        "jaimini_mirror": jaimini_mirror,
        "dasha_sync": dasha_sync,
        "synastry_aspects": degree_aspects,
        "vedic_drishti": vedic_drishti,
        "aspect_counts": {"harmony": harmony_count, "tension": friction_count},
        "overlay_planets": {
            "a": {p: {"lon": chart_a["planets"][p]["longitude"], "sign": chart_a["planets"][p]["sign"], "dms": chart_a["planets"][p]["dms"]} for p in ALL_PLANETS},
            "b": {p: {"lon": chart_b["planets"][p]["longitude"], "sign": chart_b["planets"][p]["sign"], "dms": chart_b["planets"][p]["dms"]} for p in ALL_PLANETS},
            "asc_a": chart_a["houses"]["ascendant"]["sign_id"] if has_asc_a else 0,
            "asc_a_lon": chart_a["houses"]["ascendant"]["longitude"] if has_asc_a else None,
            "asc_b_lon": chart_b["houses"]["ascendant"]["longitude"] if has_asc_b else None,
            "asc_a_known": has_asc_a,
            "asc_b_known": has_asc_b,
            "personal_planets": FOCUS_PLANETS,
        },
        "summary_cards": {
            "click": click,
            "patience": patience,
            "thrive": thrive,
        },
        "conversation_starters": conversation_starters,
    }


GUIDED_QUESTIONS: List[Dict[str, str]] = [
    {"id": "career_leap", "label": "When is my next big career leap?"},
    {"id": "job_vs_business", "label": "Should I pursue a job or business?"},
    {"id": "finances_12m", "label": "How are my finances looking over the next 12 months?"},
    {"id": "friction_now", "label": "What's causing friction right now?"},
    {"id": "direction_city", "label": "Best direction / city type for growth?"},
    {"id": "relationships", "label": "How do my relationships & marriage look?"},
    {"id": "hidden_gift", "label": "What is my strongest hidden gift?"},
    {"id": "next_90_days", "label": "What should I focus on in the next 90 days?"},
    {"id": "best_habit", "label": "Which planetary habit will help me most?"},
]


def answer_guided_question(chart: Dict[str, Any], question_id: str, transits: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """100% deterministic, rule-cited answer generator using verified chart JSON."""
    if not chart["meta"]["birth_time_known"] or not chart.get("houses"):
        return {
            "question": question_id,
            "headline": "Exact Birth Time Needed for Full Synthesis",
            "answer_plain": "Your chart currently lacks an exact birth time, so Ascendant, houses, D10, Shadbala, and Dashas are intentionally hidden. Enter a birth time to unlock tailored answers.",
            "answer_scholar": "Chandra Lagna mode active; house-based rules withheld.",
            "basis": ["Birth time unknown guard active"],
        }

    planets = chart["planets"]
    states = chart["states"]
    sb = chart["shadbala"]["shadbala"]
    asc = chart["houses"]["ascendant"]
    sav = chart["ashtakavarga"]["sav"]
    sav_by_h = chart["ashtakavarga"]["sav_by_house"]
    pb = chart.get("playbook") or {}
    va = (chart.get("dashas") or {}).get("vimshottari", {}).get("active") or {}
    md, ad, pd = va.get("mahadasha", "Sun"), va.get("antardasha", "Moon"), va.get("pratyantardasha", "Mars")
    l10 = SIGN_LORDS[(asc["sign_id"] + 9) % 12]
    l7 = SIGN_LORDS[(asc["sign_id"] + 6) % 12]
    sorted_sb = sorted(SEVEN_PLANETS, key=lambda p: sb[p]["ratio"], reverse=True)
    top_p, low_p = sorted_sb[0], sorted_sb[-1]
    d10_asc = chart["vargas"]["vargas"]["D10"]["placements"]["Ascendant"]["sign"]
    d9_asc = chart["vargas"]["vargas"]["D9"]["placements"]["Ascendant"]["sign"]
    sav10 = sav[(asc["sign_id"] + 9) % 12]

    if question_id == "career_leap":
        windows = (pb.get("wealth") or {}).get("prosperity_windows") or []
        win_txt = ", ".join(f"{w['period']} ({w['start']} → {w['end']})" for w in windows[:2]) or f"{md}–{ad}"
        dt_houses = [f"H{x['house_from_lagna']} ({x['sign']})" for x in (transits or {}).get("double_transit", [])]
        return {
            "question": "When is my next big career leap?",
            "headline": f"Momentum builds around {md}–{ad} & upcoming window(s)",
            "answer_plain": f"Your 10th house of career ({SIGN_NAMES[(asc['sign_id'] + 9) % 12]}, {sav10} SAV bindus) is ruled by {l10} in H{planets[l10]['house']}. Key upcoming expansion windows: {win_txt}." + (f" Right now Jupiter & Saturn double-transit activates {', '.join(dt_houses)}." if dt_houses else ""),
            "answer_scholar": f"10th lord {l10} ({states[l10]['dignity']}, {sb[l10]['ratio']}× Shadbala) · D10 Asc {d10_asc} · Active {md}/{ad}/{pd} · Double Transit: {', '.join(dt_houses) or 'none'}.",
            "basis": [f"H10 SAV = {sav10}", f"{l10} in {planets[l10]['sign']} H{planets[l10]['house']}", f"D10 Asc: {d10_asc}", f"Active: {md}–{ad}–{pd}"],
        }

    if question_id == "job_vs_business":
        ind_score = sum(1 for h in (3, 7, 10, 11) if planets[l10]["house"] == h) + (1 if sb["Mars"]["ratio"] >= 1.1 or sb["Rahu"] else 0) + (1 if planets["Sun"]["house"] in (1, 10, 11) else 0)
        leaning = "Hybrid / Independent Consulting or Ownership" if planets[l10]["house"] in (1, 3, 7, 11) else "Structured Salaried Leadership / Specialist Track (with side equity)"
        return {
            "question": "Should I pursue a job or business?",
            "headline": leaning,
            "answer_plain": f"With 10th lord {l10} placed in H{planets[l10]['house']} and D10 rising in {d10_asc}, your chart favors {leaning.lower()}. Let {top_p} ({sb[top_p]['ratio']}× Shadbala) anchor your primary revenue model.",
            "answer_scholar": f"H6 (service) SAV {sav[(asc['sign_id']+5)%12]} vs H7 (business) SAV {sav[(asc['sign_id']+6)%12]} · H10 lord {l10} in H{planets[l10]['house']} · IndScore={ind_score}.",
            "basis": [f"H6 SAV {sav[(asc['sign_id']+5)%12]} vs H7 SAV {sav[(asc['sign_id']+6)%12]}", f"Top Shadbala: {top_p} ({sb[top_p]['ratio']}×)", f"D10 Asc: {d10_asc}"],
        }

    if question_id == "finances_12m":
        w = pb.get("wealth") or {}
        return {
            "question": "How are my finances looking over the next 12 months?",
            "headline": f"Wealth Rating: {w.get('rating', 'Balanced')} ({w.get('score', 65)}/100)",
            "answer_plain": f"In {md}–{ad}, lean into your strongest channel ({w.get('channels', [{}])[0].get('name', 'core skill growth')}). Watch leaks: {(w.get('leaks') or ['protect savings rate'])[0]}",
            "answer_scholar": w.get("basis", f"Active {md}–{ad}"),
            "basis": [w.get("basis", "Dhana blueprint"), f"Active {md}–{ad}", f"D2 Hora {w.get('hora_balance', {})}"],
        }

    if question_id == "friction_now":
        sade = ((transits or {}).get("sade_sati") or {}).get("phase", "Check Today & Transits")
        return {
            "question": "What's causing friction right now?",
            "headline": f"Watch {low_p} bandwidth & {ad} House {planets[ad]['house']} themes",
            "answer_plain": f"Friction typically pools around your lighter-stamina planet ({low_p}, {sb[low_p]['ratio']}× Shadbala) and active sub-period lord {ad} (H{planets[ad]['house']}). Saturn status: {sade}.",
            "answer_scholar": f"Lowest Shadbala: {low_p} ({sb[low_p]['total_rupas']}R, {sb[low_p]['ratio']}×) · Active AD {ad} ({states[ad]['dignity']}) · Saturn: {sade}.",
            "basis": [f"{low_p} Shadbala {sb[low_p]['ratio']}×", f"Active AD {ad} in H{planets[ad]['house']}", f"Saturn: {sade}"],
        }

    if question_id == "direction_city":
        best_h = max(sav_by_h, key=lambda x: x["bindus"])
        sign_dir = SIGNS[best_h["sign_id"]]["direction"]
        elem = SIGNS[best_h["sign_id"]]["element"]
        city_type = {"Fire": "energetic, ambitious hub cities", "Earth": "stable financial/industrial centers", "Air": "tech, media & networking metros", "Water": "coastal, calm or wellness-rich cities"}[elem]
        return {
            "question": "Best direction / city type for growth?",
            "headline": f"{sign_dir} Direction · {city_type.title()}",
            "answer_plain": f"Your strongest Ashtakavarga house is H{best_h['house']} ({best_h['sign']}, {best_h['bindus']} SAV bindus) — governed by {sign_dir} / {elem}. Environments that feel like {city_type} tend to flow more naturally.",
            "answer_scholar": f"Max SAV = {best_h['bindus']} in {best_h['sign']} ({sign_dir}, {elem} tatva) · Foreign H12 SAV = {sav[(asc['sign_id']+11)%12]}.",
            "basis": [f"Max SAV H{best_h['house']} ({best_h['sign']}, {best_h['bindus']})", f"H12 SAV {sav[(asc['sign_id']+11)%12]}"],
        }

    if question_id == "relationships":
        g = (chart.get("meta") or {}).get("gender", "unspecified")
        sp_p = "Jupiter" if g == "female" else "Venus" if g == "male" else None
        sp_line = (
            f" Under traditional {'Stri Jataka' if g == 'female' else 'Purusha Jataka'} focus, {sp_p} in {planets[sp_p]['sign']} (H{planets[sp_p]['house']}) adds extra context alongside {'Venus' if sp_p == 'Jupiter' else 'Jupiter'}."
            if sp_p else f" Both Venus ({planets['Venus']['sign']} H{planets['Venus']['house']}) and Jupiter ({planets['Jupiter']['sign']} H{planets['Jupiter']['house']}) are evaluated together."
        )
        return {
            "question": "How do my relationships & marriage look?",
            "headline": f"H7 ({SIGN_NAMES[(asc['sign_id']+6)%12]}) · D9 Asc {d9_asc}",
            "answer_plain": f"Partnership themes are shaped by 7th lord {l7} in {planets[l7]['sign']} (H{planets[l7]['house']}).{sp_line} Clarity and mutual respect outperform rushing.",
            "answer_scholar": f"H7 lord {l7} ({states[l7]['dignity']}, {sb[l7]['ratio']}×) · Venus ({states['Venus']['dignity']}) · Jupiter ({states['Jupiter']['dignity']}) · H7 SAV {sav[(asc['sign_id']+6)%12]} · D9 Asc {d9_asc}" + (f" · Classical Karaka focus: {sp_p}." if sp_p else "."),
            "basis": [f"H7 lord {l7} in H{planets[l7]['house']}", f"Venus in {planets['Venus']['sign']} H{planets['Venus']['house']}", f"Jupiter in {planets['Jupiter']['sign']} H{planets['Jupiter']['house']}", f"D9 Asc: {d9_asc}"],
        }

    if question_id == "hidden_gift":
        yogas = (chart.get("yogas") or {}).get("yogas") or []
        top_y = yogas[0]["name"] if yogas else f"{top_p} strength"
        ak = next((k["planet"] for k in (chart.get("jaimini") or {}).get("karakas_7", []) if k["code"] == "AK"), top_p)
        return {
            "question": "What is my strongest hidden gift?",
            "headline": f"{top_y} & {ak} Soul Focus",
            "answer_plain": f"Your standout natural gift pairs {top_p} ({PLANET_META[top_p]['karaka'].lower()}) with Atmakaraka {ak} and {top_y}. You shine most when trusting these instincts.",
            "answer_scholar": f"Top Shadbala {top_p} ({sb[top_p]['ratio']}×) · Jaimini AK={ak} · Karakamsa={chart['jaimini']['karakamsa']['sign']}.",
            "basis": [f"Top Shadbala: {top_p}", f"Atmakaraka: {ak}", f"Top Yoga: {top_y}"],
        }

    if question_id == "next_90_days":
        return {
            "question": "What should I focus on in the next 90 days?",
            "headline": (pb.get("excel") or {}).get("work_mode", "Focused execution"),
            "answer_plain": (pb.get("excel") or {}).get("strategy_90_days", f"Align efforts with {md}–{ad} themes."),
            "answer_scholar": f"Active {md} MD / {ad} AD / {pd} PD · AD ends {va.get('ad_end')}.",
            "basis": [f"Active {md}–{ad}–{pd}", f"AD lord {ad} in H{planets[ad]['house']}"],
        }

    # best_habit fallback
    rem0 = (pb.get("remedies") or [{}])[0]
    return {
        "question": "Which planetary habit will help me most?",
        "headline": f"{rem0.get('weekday', 'Daily')} Alignment for {ad}",
        "answer_plain": rem0.get("lifestyle", "Protect consistent sleep, honest speech, and weekly reflection."),
        "answer_scholar": f"Active AD lord {ad} · Mantra: {rem0.get('mantra', {}).get('text', '—')}",
        "basis": [rem0.get("basis", f"Active {md}–{ad}")],
    }
