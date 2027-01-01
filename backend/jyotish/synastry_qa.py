"""Enhanced Synastry Studio (Romance / Co-Founder / Friendship) & Guided Chart Q&A Engine."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

from .constants import HOUSE_SIGNIFICATIONS, PLANET_META, SEVEN_PLANETS, SIGN_LORDS, SIGN_NAMES, SIGNS
from .matching import compute_compatibility
from .parashari import angular_dist


def compute_synastry(
    chart_a: Dict[str, Any],
    chart_b: Dict[str, Any],
    label_a: str = "Person A",
    label_b: str = "Person B",
    mode: str = "romance",
) -> Dict[str, Any]:
    """Compute Ashtakoota + Dashakoota + D9 cross-check + Dual-Ring aspect vectors + mode lens."""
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

    # Mode-specific Plain-English Bento Cards
    koota_map = {k["koota"]: k["score"] for k in base["ashtakoota"]}
    strong_kootas = [k["koota"] for k in base["ashtakoota"] if k["score"] / k["max"] >= 0.7]
    weak_kootas = [k["koota"] for k in base["ashtakoota"] if k["score"] / k["max"] <= 0.25]

    if mode == "business":
        click = f"Complementary execution & trust markers across {', '.join(strong_kootas[:3]) or 'Graha Maitri'}. {harmony_count} harmonious inter-chart links support momentum."
        patience = f"Watch decision-style friction on {', '.join(weak_kootas[:2]) or 'control & pacing'}. {friction_count} square/opposition links require explicit role boundaries."
        thrive = "Put equity, KPIs, and exit rules in writing early. Leverage Mercury/Saturn strengths for operations while assigning Jupiter/Sun roles to vision & partnerships."
    elif mode == "friendship":
        click = f"Natural warmth and shared wavelength highlighted by {', '.join(strong_kootas[:3]) or 'Tara & Maitri'} ({harmony_count} supportive planetary links)."
        patience = f"Occasional misunderstandings can surface around {', '.join(weak_kootas[:2]) or 'communication tempo'} — give each other breathing room."
        thrive = "Balance lighthearted shared adventures with honest check-ins whenever emotions flare."
    else:
        click = f"Strong lunar resonance in {', '.join(strong_kootas[:3]) or 'Graha Maitri & Tara'} with {harmony_count} harmonious cross-chart aspects supporting mutual affection."
        patience = f"Give extra tenderness around {', '.join(weak_kootas[:2]) or 'daily routines'}. " + (base["dosha_summary"]["kuja_balance"])
        thrive = "Prioritize weekly uninterrupted listening time, respect different emotional speeds, and rely on cancellations & D9 depth rather than a single Koota score."

    return {
        **base,
        "mode": mode,
        "d9_check": d9_check,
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
