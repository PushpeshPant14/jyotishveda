"""Grounded Classical Interpretation Generator & Anti-Hallucination Validator.

100% deterministic offline classical synthesis citing exact placements,
dignities, house lordships, avasthas, shadbala, yogas, and active dashas.
Also provides prompt construction and fact-checking for optional BYOK AI Q&A.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

from .constants import HOUSE_SIGNIFICATIONS, PLANET_META, SIGN_LORDS, SIGN_NAMES, SIGNS

LAGNA_THEMES: Dict[str, str] = {
    "Aries": "Action-oriented, pioneering, direct, and courageous temperament governed by Mars.",
    "Taurus": "Steady, sensory, pragmatic, and comfort-seeking nature governed by Venus.",
    "Gemini": "Curious, articulate, versatile, and intellectually agile nature governed by Mercury.",
    "Cancer": "Protective, intuitive, deeply emotional, and home-centered nature governed by the Moon.",
    "Leo": "Dignified, expressive, creative, and leadership-driven nature governed by the Sun.",
    "Virgo": "Analytical, service-oriented, meticulous, and discerning nature governed by Mercury.",
    "Libra": "Diplomatic, aesthetic, partnership-oriented, and fairness-driven nature governed by Venus.",
    "Scorpio": "Intense, investigative, resilient, and transformative nature governed by Mars.",
    "Sagittarius": "Philosophical, idealistic, optimistic, and truth-seeking nature governed by Jupiter.",
    "Capricorn": "Disciplined, ambitious, structured, and enduring nature governed by Saturn.",
    "Aquarius": "Independent, systemic, humanitarian, and unconventional nature governed by Saturn.",
    "Pisces": "Empathetic, imaginative, spiritual, and holistic nature governed by Jupiter.",
}

PLANET_HOUSE_NOTES: Dict[str, str] = {
    "Sun": "focuses vitality, confidence, father/authority themes, and visibility",
    "Moon": "shapes emotional sensitivity, instincts, nourishment, and public connection",
    "Mars": "channels energy, initiative, courage, competition, and decisive action",
    "Mercury": "directs intellect, communication, commerce, analysis, and learning",
    "Jupiter": "expands wisdom, ethics, mentors, growth, optimism, and opportunity",
    "Venus": "enhances harmony, aesthetics, pleasure, relationships, and creative value",
    "Saturn": "builds endurance, responsibility, long-term mastery, delays, and realism",
    "Rahu": "amplifies ambition, novelty, unconventional pathways, and foreign links",
    "Ketu": "deepens detachment, inner insight, precision, and spiritual letting-go",
}


def generate_grounded_reading(chart: Dict[str, Any]) -> Dict[str, Any]:
    """Build deterministic, zero-hallucination classical Jyotish reading from computed JSON."""
    planets = chart["planets"]
    birth_time_known = chart["meta"]["birth_time_known"]
    moon = planets["Moon"]
    sun = planets["Sun"]

    sections: List[Dict[str, Any]] = []

    # 1. Core Identity (Lagna if time known, plus Moon & Sun)
    if birth_time_known and chart.get("houses"):
        asc = chart["houses"]["ascendant"]
        asc_lord = asc["sign_lord"]
        al_house = planets[asc_lord].get("house")
        core_points = [
            {
                "heading": f"Ascendant (Lagna): {asc['sign']} ({asc['sign_sanskrit']}) at {asc['dms']}",
                "citation": f"Lagna in {asc['nakshatra']} Pada {asc['pada']}; Lagna lord {asc_lord} in {planets[asc_lord]['sign']} (House {al_house})",
                "text": f"{LAGNA_THEMES[asc['sign']]} Your chart ruler {asc_lord} sits in House {al_house} ({HOUSE_SIGNIFICATIONS[al_house - 1]['theme']}), directing life energy toward those domains.",
            },
            {
                "heading": f"Moon Sign (Janma Rashi): {moon['sign']} at {moon['dms']}",
                "citation": f"Nakshatra: {moon['nakshatra']} Pada {moon['pada']} (Lord: {moon['nakshatra_lord']})",
                "text": f"Mind and emotional patterns reflect {moon['sign']} ({SIGNS[moon['sign_id']]['element']} / {SIGNS[moon['sign_id']]['modality']}). Birth Nakshatra {moon['nakshatra']} is governed by {moon['nakshatra_lord']}.",
            },
            {
                "heading": f"Sun Sign (Surya Rashi): {sun['sign']} at {sun['dms']}",
                "citation": f"Sun in {sun['nakshatra']} Pada {sun['pada']}",
                "text": f"Core vitality and sense of purpose express through {sun['sign']} ({SIGNS[sun['sign_id']]['element']} element).",
            },
        ]
        gender = (chart.get("meta") or {}).get("gender", "unspecified")
        if gender in ("female", "male"):
            sp_k = "Jupiter" if gender == "female" else "Venus"
            alt_k = "Venus" if gender == "female" else "Jupiter"
            trad_lbl = "Stri Jataka" if gender == "female" else "Purusha Jataka"
            d9_sp = ((chart.get("vargas") or {}).get("vargas") or {}).get("D9", {}).get("placements", {}).get(sp_k, {}).get("sign", "—")
            core_points.append({
                "heading": f"Classical Spouse Karaka Focus ({trad_lbl}): {sp_k}",
                "citation": f"{sp_k} in {planets[sp_k]['sign']} (H{planets[sp_k].get('house', '?')}) · D9 {d9_sp} · alongside {alt_k} & 7th House",
                "text": f"Traditional {trad_lbl} commentary gives added weight to {sp_k} as spouse significator alongside the 7th house lord, D9 Navamsa, and {alt_k}. Underlying astronomical placements are identical regardless of gender.",
            })
        sections.append({
            "id": "identity",
            "title": "Core Blueprint (Lagna, Moon & Sun)",
            "source": "BPHS Ch. 11–12 & Brihat Jataka",
            "points": core_points,
        })
    else:
        sections.append({
            "id": "identity",
            "title": "Core Blueprint (Birth Time Unknown)",
            "source": "Brihat Jataka (Chandra/Surya Lagna mode)",
            "points": [
                {
                    "heading": f"Moon Sign (Chandra Rashi): {moon['sign']} (approximate midday)",
                    "citation": f"Birth time unknown — Ascendant, Bhavas, Vargas & Dashas intentionally hidden",
                    "text": "When birth time is unknown, Jyotisha evaluates planetary signs without inventing a Lagna. Confirm exact birth time to unlock houses, divisional charts, KP cusps, and Shadbala.",
                },
            ],
        })

    # 2. Planetary Interpretations
    states = chart.get("states") or {}
    shadbala = (chart.get("shadbala") or {}).get("shadbala") or {}
    planet_points = []
    for p_name, pd in planets.items():
        st = states.get(p_name, {})
        sb = shadbala.get(p_name)
        dig = st.get("dignity", "—")
        rx_tag = " [Retrograde]" if pd.get("is_retrograde") else ""
        comb_tag = " [Combust]" if st.get("is_combust") else ""
        h_val = pd.get("house")
        h_theme = HOUSE_SIGNIFICATIONS[h_val - 1]["theme"] if h_val else "Sign-only"
        sb_txt = f" Shadbala: {sb['total_rupas']} Rupas ({sb['ratio']}× required, Rank #{sb['rank']})." if sb else ""
        owned = pd.get("owned_houses", [])
        own_txt = f" Rules House(s) {', '.join(str(x) for x in owned)}." if owned else ""
        cite = f"{p_name} in {pd['sign']} {pd['dms']}" + (f" (H{h_val})" if h_val else "") + f" · {pd['nakshatra']} P{pd['pada']} · {dig}{rx_tag}{comb_tag}"
        planet_points.append({
            "heading": f"{p_name} ({PLANET_META[p_name]['sanskrit']})",
            "citation": cite,
            "text": f"In {h_theme}, {p_name} {PLANET_HOUSE_NOTES[p_name]}.{own_txt}{sb_txt} Avastha: {st.get('avasthas', {}).get('baladi', '—')} / {st.get('avasthas', {}).get('deeptadi', '—')}.",
        })
    sections.append({
        "id": "planets",
        "title": "Navagraha Placements (Grounded in Computed Degrees)",
        "source": "BPHS Ch. 3, 27 & Phaladeepika",
        "points": planet_points,
    })

    # 3. Active Dasha Reading
    dashas = chart.get("dashas") or {}
    if (dashas.get("vimshottari") or {}).get("active"):
        va = dashas["vimshottari"]["active"]
        md = va["mahadasha"]
        ad = va["antardasha"]
        pd_l = va.get("pratyantardasha")
        md_info = planets.get(md, {})
        ad_info = planets.get(ad, {})
        d_points = []
        if md and md_info:
            d_points.append({
                "heading": f"Active Vimshottari Mahadasha: {md} (until {va['md_end']})",
                "citation": f"{md} in {md_info['sign']} (House {md_info.get('house', '?')}), rules H{md_info.get('owned_houses', [])}",
                "text": f"Major life chapter governed by {md} themes ({PLANET_META[md]['karaka']}), especially manifesting through House {md_info.get('house', '?')}.",
            })
        if ad and ad_info:
            d_points.append({
                "heading": f"Active Antardasha: {ad} (until {va['ad_end']})" + (f" · PD: {pd_l}" if pd_l else ""),
                "citation": f"{ad} in {ad_info['sign']} (House {ad_info.get('house', '?')}), dignity {states.get(ad, {}).get('dignity', '—')}",
                "text": f"Current sub-period modulates {md} through {ad}'s house ({ad_info.get('house', '?')}) and lordship ({ad_info.get('owned_houses', [])}).",
            })
        if dashas.get("chara", {}).get("active", {}).get("mahadasha"):
            ca = dashas["chara"]["active"]
            d_points.append({
                "heading": f"Active Jaimini Chara Dasha: {ca['mahadasha']} – {ca['antardasha']}",
                "citation": f"Cross-check period (until {ca['md_end']})",
                "text": f"K.N. Rao sign-based cross-verification highlights {ca['mahadasha']} sign themes alongside Vimshottari.",
            })
        sections.append({
            "id": "dasha",
            "title": "Current Timing (Active Dashas)",
            "source": "BPHS Ch. 46 & Jaimini Sutras",
            "points": d_points,
        })

    # 4. Yogas Highlights
    yogas_data = chart.get("yogas") or {}
    if yogas_data.get("yogas"):
        y_pts = [
            {
                "heading": f"{y['name']} ({y['strength']})",
                "citation": f"{y['source']} · {y['reason']}",
                "text": y["effect"],
            }
            for y in yogas_data["yogas"][:10]
        ]
        sections.append({
            "id": "yogas",
            "title": "Key Classical Yogas Present",
            "source": "BPHS / Phaladeepika / Saravali",
            "points": y_pts,
        })

    return {
        "mode": "deterministic_classical",
        "sections": sections,
        "boundary_note": "Astrology is a traditional cultural and reflective framework, not a substitute for medical, legal, financial, or psychological advice. Every statement above cites the exact calculated chart factor.",
    }


def build_grounded_ai_prompt(chart: Dict[str, Any], question: str) -> str:
    """Build strict anti-hallucination system/user prompt containing ONLY verified computed facts."""
    compact_planets = {
        p: {
            "sign": d["sign"],
            "dms": d["dms"],
            "house": d.get("house"),
            "nakshatra": f"{d['nakshatra']} P{d['pada']}",
            "retrograde": d["is_retrograde"],
            "dignity": (chart.get("states") or {}).get(p, {}).get("dignity"),
            "owned_houses": d.get("owned_houses", []),
            "shadbala_ratio": ((chart.get("shadbala") or {}).get("shadbala") or {}).get(p, {}).get("ratio"),
        }
        for p, d in chart["planets"].items()
    }
    facts = {
        "meta": chart["meta"],
        "ascendant": chart["houses"]["ascendant"] if chart.get("houses") else None,
        "planets": compact_planets,
        "active_dashas": {
            "vimshottari": ((chart.get("dashas") or {}).get("vimshottari") or {}).get("active"),
            "yogini": ((chart.get("dashas") or {}).get("yogini") or {}).get("active"),
            "chara": ((chart.get("dashas") or {}).get("chara") or {}).get("active"),
        },
        "jaimini_karakas_7": (chart.get("jaimini") or {}).get("karakas_7"),
        "yogas": [y["name"] + " (" + y["reason"] + ")" for y in (chart.get("yogas") or {}).get("yogas", [])],
        "doshas": [d["name"] + (" [cancelled]" if d["is_cancelled"] else "") for d in (chart.get("yogas") or {}).get("doshas", [])],
        "sav": (chart.get("ashtakavarga") or {}).get("sav_by_house"),
    }
    return (
        "You are a disciplined, scholarly Jyotish Acharya answering a user question STRICTLY "
        "from the verified Swiss Ephemeris JSON chart data below.\n"
        "RULES:\n"
        "1. NEVER invent, recalculate, or guess any planetary sign, degree, house, dasha, or yoga not explicitly in the JSON.\n"
        "2. Cite exact placements (e.g., 'Saturn in Capricorn H7 at 01°31') for every claim.\n"
        "3. State clearly when multiple Vedic traditions (Parashari, Jaimini, KP, Lal Kitab) agree or differ.\n"
        "4. Include reflective, empowering phrasing; NEVER give medical, legal, financial, or fatalistic predictions.\n"
        "5. If birth_time_known is false, refuse to mention Ascendant, Houses, or Divisional Charts.\n\n"
        f"VERIFIED CHART JSON:\n{facts}\n\n"
        f"USER QUESTION: {question}"
    )


def verify_ai_response_placements(text: str, chart: Dict[str, Any]) -> Dict[str, Any]:
    """Check if an AI answer incorrectly claims '<Planet> in <WrongSign>'."""
    sign_pat = "|".join(SIGN_NAMES)
    planet_pat = "|".join(chart["planets"].keys())
    pattern = re.compile(rf"\b({planet_pat})\s+in\s+({sign_pat})\b", re.IGNORECASE)
    mismatches: List[str] = []
    verified: List[str] = []
    for m in pattern.finditer(text):
        p = m.group(1).capitalize()
        claimed_sign = m.group(2).capitalize()
        actual_sign = chart["planets"][p]["sign"]
        if claimed_sign != actual_sign:
            mismatches.append(f"Flagged: '{p} in {claimed_sign}' (computed D1 sign is {actual_sign})")
        else:
            verified.append(f"{p} in {actual_sign}")
    return {
        "verified_mentions": sorted(set(verified)),
        "potential_mismatches": sorted(set(mismatches)),
        "clean": len(mismatches) == 0,
    }
