"""Enhanced Synastry Studio (Romance / Co-Founder / Friendship) & Guided Chart Q&A Engine."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

from .constants import HOUSE_SIGNIFICATIONS, PLANET_META, SEVEN_PLANETS, SIGN_LORDS, SIGN_NAMES, SIGNS
from .matching import compute_compatibility
from .parashari import angular_dist


HOUSE_OVERLAY_MEANINGS = {
    1: "Self & Presence — highlights personal chemistry and how naturally you energize each other's confidence.",
    2: "Values & Money — spotlights shared lifestyle habits, savings attitude, and spoken warmth.",
    3: "Communication — fuels curiosity, daily chatting, short trips, and playful banter.",
    4: "Home & Emotional Roots — builds a feeling of belonging, family comfort, and inner safety.",
    5: "Romance & Creativity — brings joy, affection, shared hobbies, and lighthearted fun.",
    6: "Daily Habits & Service — calls for clear teamwork around chores, schedules, and practical support.",
    7: "Partnership Mirror — classic strong magnet for one-on-one commitment and balancing needs.",
    8: "Depth & Trust — creates intense emotional bond and transformation; thrives on total honesty.",
    9: "Growth & Beliefs — expands worldview, travel, learning, and mutual mentorship.",
    10: "Ambition & Reputation — supports public teamwork, career goals, and mutual pride.",
    11: "Friendship & Dreams — strengthens easy camaraderie, social circles, and shared future plans.",
    12: "Quiet Connection — encourages private empathy, rest together, and healthy personal space.",
}


def _aspect_meaning(pa: str, pb: str, nature: str) -> str:
    pair = {pa, pb}
    if pair == {"Sun", "Moon"}:
        return "Core identity meets emotional instinct — classic warmth & complementary rhythm." if nature == "harmony" else "Head vs heart timing can differ; validate feelings before solving."
    if pair == {"Venus", "Mars"}:
        return "Classic romantic spark and energetic attraction." if nature == "harmony" else "Strong chemistry with occasional sharp pacing — balance passion with patience."
    if "Venus" in pair and "Jupiter" in pair:
        return "Generous affection, kindness, and optimism together."
    if "Mercury" in pair:
        return "Smooth conversation and shared curiosity." if nature == "harmony" else "Watch talking past each other — paraphrase to confirm understanding."
    if "Saturn" in pair:
        return "Steady loyalty, durability, and shared responsibility." if nature == "harmony" else "Growth edge around control, deadlines, or emotional vulnerability — keep kindness first."
    if "Moon" in pair and "Jupiter" in pair:
        return "Emotional safety, forgiveness, and supportive encouragement."
    if "Moon" in pair and "Venus" in pair:
        return "Gentle tenderness, harmony, and domestic comfort."
    if pair == {"Mars", "Mars"} or "Mars" in pair and "Sun" in pair:
        return "High drive and shared courage." if nature == "harmony" else "Competing wills — agree on clear ownership and cool-down pauses."
    return "Natural ease and mutual reinforcement." if nature == "harmony" else "Productive contrast that rewards clear communication."


def _overlay_list(source_chart: Dict[str, Any], target_chart: Dict[str, Any], src_name: str, tgt_name: str) -> List[Dict[str, Any]]:
    if not target_chart.get("houses"):
        return []
    asc_s = target_chart["houses"]["ascendant"]["sign_id"]
    out: List[Dict[str, Any]] = []
    for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        pd = source_chart["planets"][p]
        h_in_target = ((pd["sign_id"] - asc_s) % 12) + 1
        out.append({
            "planet": p,
            "sign": pd["sign"],
            "house": h_in_target,
            "theme": HOUSE_SIGNIFICATIONS[h_in_target - 1]["theme"],
            "meaning": f"{src_name}'s {p} lands in {tgt_name}'s House {h_in_target}: {HOUSE_OVERLAY_MEANINGS[h_in_target]}",
        })
    return out


def _jaimini_partner_mirror(chart_a: Dict[str, Any], chart_b: Dict[str, Any], label_a: str, label_b: str) -> Dict[str, Any]:
    if not (chart_a.get("jaimini") and chart_b.get("jaimini") and chart_a.get("houses") and chart_b.get("houses")):
        return {"available": False}
    dk_a = next((k for k in chart_a["jaimini"]["karakas_7"] if k["code"] == "DK"), None)
    dk_b = next((k for k in chart_b["jaimini"]["karakas_7"] if k["code"] == "DK"), None)
    ul_a = next((p for p in chart_a["jaimini"]["arudha_padas"] if p["code"] == "UL"), None)
    ul_b = next((p for p in chart_b["jaimini"]["arudha_padas"] if p["code"] == "UL"), None)
    note_a = (
        f"{label_a}'s Darakaraka ({dk_a['planet']} in {dk_a['sign']}) mirrors {label_b}'s "
        + ("Moon/Rising sign!" if dk_a["sign"] in (chart_b["planets"]["Moon"]["sign"], chart_b["houses"]["ascendant"]["sign"]) else "complementary growth style.")
    ) if dk_a else ""
    note_b = (
        f"{label_b}'s Darakaraka ({dk_b['planet']} in {dk_b['sign']}) mirrors {label_a}'s "
        + ("Moon/Rising sign!" if dk_b["sign"] in (chart_a["planets"]["Moon"]["sign"], chart_a["houses"]["ascendant"]["sign"]) else "complementary growth style.")
    ) if dk_b else ""
    return {
        "available": True,
        "dk_a": dk_a, "dk_b": dk_b,
        "ul_a": ul_a["arudha_sign"] if ul_a else None,
        "ul_b": ul_b["arudha_sign"] if ul_b else None,
        "ul_axis_note": (
            f"Upapada Lagna (UL): {ul_a['arudha_sign']} × {ul_b['arudha_sign']}"
            if ul_a and ul_b else ""
        ),
        "notes": [n for n in (note_a, note_b) if n],
    }


def _dasha_sync_summary(chart_a: Dict[str, Any], chart_b: Dict[str, Any], label_a: str, label_b: str) -> Dict[str, Any]:
    va = ((chart_a.get("dashas") or {}).get("vimshottari") or {}).get("active")
    vb = ((chart_b.get("dashas") or {}).get("vimshottari") or {}).get("active")
    if not va or not vb:
        return {"available": False}
    expansion = {"Jupiter", "Venus", "Moon", "Mercury"}
    phase_of = lambda lord: "Expansion / Connection" if lord in expansion else "Building / Focus" if lord in {"Saturn", "Sun", "Mars"} else "Change / Exploration"
    pa, pb = phase_of(va["antardasha"]), phase_of(vb["antardasha"])
    sync_note = (
        f"Both {label_a} and {label_b} are in similar life-tempo seasons ({pa}) — easy to align priorities."
        if pa == pb
        else f"{label_a} is in a {pa} season while {label_b} is in a {pb} season — respect differing bandwidth and celebrate complementary strengths."
    )
    return {
        "available": True,
        "a": {"md": va["mahadasha"], "ad": va["antardasha"], "pd": va["pratyantardasha"], "ad_end": va["ad_end"], "season": pa},
        "b": {"md": vb["mahadasha"], "ad": vb["antardasha"], "pd": vb["pratyantardasha"], "ad_end": vb["ad_end"], "season": pb},
        "sync_note": sync_note,
    }


def compute_synastry(
    chart_a: Dict[str, Any],
    chart_b: Dict[str, Any],
    label_a: str = "Person A",
    label_b: str = "Person B",
    mode: str = "romance",
) -> Dict[str, Any]:
    """Compute Ashtakoota + Dashakoota + D9 + House Overlays + 6 Relationship Dimensions + Jaimini + Dasha Sync."""
    base = compute_compatibility(chart_a, chart_b, label_a=label_a, label_b=label_b)

    # Cross-chart Synastry Aspects (Person A planets vs Person B planets!)
    focus_planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    syn_aspects: List[Dict[str, Any]] = []
    harmony_count = 0
    friction_count = 0
    for pa in focus_planets:
        la = chart_a["planets"][pa]["longitude"]
        for pb in focus_planets:
            lb = chart_b["planets"][pb]["longitude"]
            sep = angular_dist(la, lb)
            if sep <= 7.0:
                kind, nature = "Conjunction", "harmony" if {pa, pb} - {"Mars", "Saturn"} else "tension"
            elif abs(sep - 120.0) <= 7.0:
                kind, nature = "Trine (120°)", "harmony"
            elif abs(sep - 60.0) <= 6.0:
                kind, nature = "Sextile (60°)", "harmony"
            elif abs(sep - 90.0) <= 6.0:
                kind, nature = "Square (90°)", "tension"
            elif abs(sep - 180.0) <= 7.0:
                kind, nature = "Opposition (180°)", "tension"
            else:
                continue
            if nature == "harmony":
                harmony_count += 1
            else:
                friction_count += 1
            syn_aspects.append({
                "planet_a": pa, "lon_a": round(la, 2),
                "planet_b": pb, "lon_b": round(lb, 2),
                "aspect": kind, "orb": round(min(abs(sep - a) for a in (0, 60, 90, 120, 180)), 2),
                "nature": nature,
                "meaning": _aspect_meaning(pa, pb, nature),
            })
    syn_aspects.sort(key=lambda x: x["orb"])

    # D9 Navamsa cross-check (Venus, Mars, Jupiter, 7th lord if birth times known)
    d9_check: Dict[str, Any] = {"available": False}
    if chart_a.get("vargas") and chart_b.get("vargas") and chart_a.get("houses") and chart_b.get("houses"):
        da = chart_a["vargas"]["vargas"]["D9"]["placements"]
        db = chart_b["vargas"]["vargas"]["D9"]["placements"]
        elem_match = lambda p1, p2: SIGNS[da[p1]["sign_id"]]["element"] == SIGNS[db[p2]["sign_id"]]["element"]
        l7_a = SIGN_LORDS[(chart_a["houses"]["ascendant"]["sign_id"] + 6) % 12]
        l7_b = SIGN_LORDS[(chart_b["houses"]["ascendant"]["sign_id"] + 6) % 12]
        d9_check = {
            "available": True,
            "venus_a": da["Venus"]["sign"], "venus_b": db["Venus"]["sign"],
            "venus_mars_harmony": elem_match("Venus", "Mars") or elem_match("Mars", "Venus") or elem_match("Venus", "Venus"),
            "jupiter_harmony": elem_match("Jupiter", "Jupiter") or ((da["Jupiter"]["sign_id"] - db["Jupiter"]["sign_id"]) % 12 in (0, 4, 6, 8)),
            "seventh_lords": f"{l7_a} ({da[l7_a]['sign']} in D9) × {l7_b} ({db[l7_b]['sign']} in D9)",
            "d9_asc_pair": f"{da['Ascendant']['sign']} × {db['Ascendant']['sign']}",
        }

    # 6 Practical Relationship Dimensions (0..100 calm ease indices)
    koota_map = {k["koota"]: k["score"] for k in base["ashtakoota"]}
    def _dim_bonus(target_set: set[str]) -> int:
        h = sum(1 for a in syn_aspects if {a["planet_a"], a["planet_b"]} & target_set and a["nature"] == "harmony")
        t = sum(1 for a in syn_aspects if {a["planet_a"], a["planet_b"]} & target_set and a["nature"] == "tension")
        return max(-14, min(18, h * 4 - t * 2))
    clamp = lambda v: int(round(max(32, min(96, v))))
    relationship_dimensions = [
        {"id": "emotional", "label": "Emotional Safety", "score": clamp(48 + (koota_map["Tara"] / 3) * 18 + (koota_map["Bhakoot"] / 7) * 16 + _dim_bonus({"Moon"})), "note": "Moon-to-Moon axis, Tara rhythm & empathy links."},
        {"id": "communication", "label": "Communication & Friendship", "score": clamp(46 + (koota_map["Graha Maitri"] / 5) * 26 + _dim_bonus({"Mercury"})), "note": "Graha Maitri lunar rulers & Mercury aspect flow."},
        {"id": "chemistry", "label": "Chemistry & Warmth", "score": clamp(45 + (koota_map["Yoni"] / 4) * 22 + (koota_map["Vashya"] / 2) * 12 + _dim_bonus({"Venus", "Mars"})), "note": "Yoni comfort, Vashya magnetism & Venus/Mars links."},
        {"id": "values", "label": "Shared Values & Vision", "score": clamp(50 + koota_map["Varna"] * 12 + (10 if d9_check.get("jupiter_harmony") else 0) + _dim_bonus({"Jupiter", "Sun"})), "note": "Jupiter harmony, long-term principles & Varna."},
        {"id": "conflict", "label": "Conflict Repair & Patience", "score": clamp(48 + (koota_map["Gana"] / 6) * 22 + (10 if base["dosha_summary"]["papa_samyam_diff"] <= 1.5 else 0) + _dim_bonus({"Saturn", "Mars"})), "note": "Gana reaction style, Kuja/Papa balance & Saturn pacing."},
        {"id": "practical", "label": "Home & Daily Teamwork", "score": clamp(50 + (koota_map["Bhakoot"] / 7) * 16 + (10 if d9_check.get("venus_mars_harmony") else 0) + _dim_bonus({"Saturn", "Moon"})), "note": "Household rhythm, Saturn reliability & D9 depth."},
    ]

    # Mode-specific Plain-English Bento Cards + Conversation Starters
    strong_kootas = [k["koota"] for k in base["ashtakoota"] if k["score"] / k["max"] >= 0.7]
    weak_kootas = [k["koota"] for k in base["ashtakoota"] if k["score"] / k["max"] <= 0.25]

    if mode == "business":
        click = f"Complementary execution & trust markers across {', '.join(strong_kootas[:3]) or 'Graha Maitri'}. {harmony_count} harmonious inter-chart links support momentum."
        patience = f"Watch decision-style friction on {', '.join(weak_kootas[:2]) or 'control & pacing'}. {friction_count} square/opposition links require explicit role boundaries."
        thrive = "Put equity, KPIs, and exit rules in writing early. Leverage Mercury/Saturn strengths for operations while assigning Jupiter/Sun roles to vision & partnerships."
        prompts = [
            "How do we split final call authority when we disagree on speed vs. safety?",
            "What financial runway and risk ceiling makes both of us sleep comfortably?",
            "Which tasks drain each of us fastest, and how do we cover them cleanly?",
            "What does a healthy quarterly check-in look like before tension builds?",
            "If priorities change in 2 years, what fair exit or pivot terms protect our friendship?",
        ]
    elif mode == "friendship":
        click = f"Natural warmth and shared wavelength highlighted by {', '.join(strong_kootas[:3]) or 'Tara & Maitri'} ({harmony_count} supportive planetary links)."
        patience = f"Occasional misunderstandings can surface around {', '.join(weak_kootas[:2]) or 'communication tempo'} — give each other breathing room."
        thrive = "Balance lighthearted shared adventures with honest check-ins whenever emotions flare."
        prompts = [
            "How do each of us prefer to be supported on a rough day — advice, humor, or quiet listening?",
            "When schedules get busy, what low-pressure ritual keeps us connected?",
            "Are we comfortable giving gentle honest feedback directly?",
            "What shared project, trip, or learning goal would energize both of us?",
            "What personal boundaries help our friendship stay drama-free long term?",
        ]
    else:
        click = f"Strong lunar resonance in {', '.join(strong_kootas[:3]) or 'Graha Maitri & Tara'} with {harmony_count} harmonious cross-chart aspects supporting mutual affection."
        patience = f"Give extra tenderness around {', '.join(weak_kootas[:2]) or 'daily routines'}. " + (base["dosha_summary"]["kuja_balance"])
        thrive = "Prioritize weekly uninterrupted listening time, respect different emotional speeds, and rely on cancellations & D9 depth rather than a single Koota score."
        prompts = [
            "When stressed, do you need space to recharge or reassurance right away?",
            "How do we balance saving for future security with enjoying the present?",
            "What family traditions or expectations feel non-negotiable vs. flexible?",
            "What small daily gesture makes you feel genuinely seen and appreciated?",
            "What cool-down rule helps us pause respectfully before saying something sharp?",
        ]

    return {
        **base,
        "mode": mode,
        "d9_check": d9_check,
        "relationship_dimensions": relationship_dimensions,
        "house_overlays": {
            "b_in_a": _overlay_list(chart_b, chart_a, label_b, label_a),
            "a_in_b": _overlay_list(chart_a, chart_b, label_a, label_b),
        },
        "jaimini_mirror": _jaimini_partner_mirror(chart_a, chart_b, label_a, label_b),
        "dasha_sync": _dasha_sync_summary(chart_a, chart_b, label_a, label_b),
        "synastry_aspects": syn_aspects[:24],
        "aspect_counts": {"harmony": harmony_count, "tension": friction_count},
        "overlay_planets": {
            "a": {p: {"lon": chart_a["planets"][p]["longitude"], "sign": chart_a["planets"][p]["sign"]} for p in focus_planets + ["Rahu", "Ketu"]},
            "b": {p: {"lon": chart_b["planets"][p]["longitude"], "sign": chart_b["planets"][p]["sign"]} for p in focus_planets + ["Rahu", "Ketu"]},
            "asc_a": chart_a["houses"]["ascendant"]["sign_id"] if chart_a.get("houses") else 0,
        },
        "summary_cards": {
            "click": click,
            "patience": patience,
            "thrive": thrive,
        },
        "conversation_starters": prompts,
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
        return {
            "question": "How do my relationships & marriage look?",
            "headline": f"H7 ({SIGN_NAMES[(asc['sign_id']+6)%12]}) · D9 Asc {d9_asc}",
            "answer_plain": f"Partnership themes are shaped by 7th lord {l7} in {planets[l7]['sign']} (H{planets[l7]['house']}) and Venus in {planets['Venus']['sign']} (H{planets['Venus']['house']}). Clarity and mutual respect outperform rushing.",
            "answer_scholar": f"H7 lord {l7} ({states[l7]['dignity']}, {sb[l7]['ratio']}×) · Venus ({states['Venus']['dignity']}) · H7 SAV {sav[(asc['sign_id']+6)%12]} · D9 Asc {d9_asc}.",
            "basis": [f"H7 lord {l7} in H{planets[l7]['house']}", f"Venus in {planets['Venus']['sign']} H{planets['Venus']['house']}", f"D9 Asc: {d9_asc}"],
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
