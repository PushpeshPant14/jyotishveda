"""Dynamic, chart-driven Remedies & Life Playbook engine.

Every single recommendation, warning, yoga highlight, wealth channel,
prosperity window, and career strategy is computed directly from the
native's verified birth chart JSON (never generic templates).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .constants import HOUSE_SIGNIFICATIONS, PLANET_META, SEVEN_PLANETS, SIGN_LORDS, SIGN_NAMES, SIGNS

# Classical planetary Upaya knowledge base (selected dynamically per chart triggers!)
PLANET_UPAYAS: Dict[str, Dict[str, Any]] = {
    "Sun": {
        "weekday": "Sunday",
        "hora": "Sunrise (Sun Hora)",
        "color": "Warm gold / saffron / copper",
        "mantra": "Om Hram Hreem Hraum Sah Suryaya Namaha",
        "mantra_meaning": "I align with clarity, vitality, and noble purpose.",
        "mantra_count": "108× at sunrise (or 7,000 total traditional cycle)",
        "dana": "Donate wheat, jaggery, copper items, or support eye-care/elder health causes on Sundays.",
        "lifestyle": "Keep a consistent wake-up time near sunrise, take brief morning sunlight, honor promises to mentors/parents, and lead with humility instead of ego.",
        "gemstone": "Ruby (Manik)",
        "metal": "Gold or Copper",
    },
    "Moon": {
        "weekday": "Monday",
        "hora": "Moon Hora (evening / sunrise Mon)",
        "color": "Ivory / pearl white / silver",
        "mantra": "Om Shram Shreem Shraum Sah Chandraya Namaha",
        "mantra_meaning": "I cultivate calm perception, empathy, and steady emotions.",
        "mantra_count": "108× on Monday evenings",
        "dana": "Donate rice, milk, white clothes, or drinking-water support on Mondays.",
        "lifestyle": "Protect 7–8 hours of sleep, hydrate regularly, journal emotional spikes before replying, and nurture ties with mother/family caregivers.",
        "gemstone": "Natural Pearl (Moti) or Moonstone",
        "metal": "Silver",
    },
    "Mars": {
        "weekday": "Tuesday",
        "hora": "Mars Hora (morning Tue)",
        "color": "Coral red / terracotta",
        "mantra": "Om Kram Kreem Kraum Sah Bhaumaya Namaha",
        "mantra_meaning": "I channel courage and drive into disciplined, constructive action.",
        "mantra_count": "108× on Tuesdays",
        "dana": "Donate red lentils (masoor dal), jaggery, or support athletic/blood-donation/brotherhood causes on Tuesdays.",
        "lifestyle": "Burn excess friction through regular strength/cardio exercise, pause 24 hours before angry messages, and break big goals into decisive weekly sprints.",
        "gemstone": "Red Coral (Moonga)",
        "metal": "Copper or Gold",
    },
    "Mercury": {
        "weekday": "Wednesday",
        "hora": "Mercury Hora (morning Wed)",
        "color": "Emerald green",
        "mantra": "Om Bram Breem Braum Sah Budhaya Namaha",
        "mantra_meaning": "I sharpen discernment, honest speech, and skillful learning.",
        "mantra_count": "108× on Wednesdays",
        "dana": "Donate green moong dal, notebooks/books, or sponsor student education on Wednesdays.",
        "lifestyle": "Write down contracts and commitments clearly, declutter digital notes/files weekly, read deeply, and avoid gossip or scattered multitasking.",
        "gemstone": "Emerald (Panna)",
        "metal": "Gold or Panchdhatu",
    },
    "Jupiter": {
        "weekday": "Thursday",
        "hora": "Jupiter Hora (morning Thu)",
        "color": "Saffron yellow / turmeric",
        "mantra": "Om Gram Greem Graum Sah Gurave Namaha",
        "mantra_meaning": "I seek wisdom, ethical growth, gratitude, and wise counsel.",
        "mantra_count": "108× on Thursdays",
        "dana": "Donate chickpeas (chana dal), turmeric, books, or support teachers/temples/libraries on Thursdays.",
        "lifestyle": "Mentor someone younger, verify optimistic assumptions with concrete budgets, keep learning structured, and practice ethical leadership.",
        "gemstone": "Yellow Sapphire (Pukhraj)",
        "metal": "Gold",
    },
    "Venus": {
        "weekday": "Friday",
        "hora": "Venus Hora (morning Fri)",
        "color": "Soft white / pastel / cream",
        "mantra": "Om Dram Dreem Draum Sah Shukraya Namaha",
        "mantra_meaning": "I honor harmony, creative beauty, mutual respect, and grace.",
        "mantra_count": "108× on Fridays",
        "dana": "Donate white sweets, curd, clothing, or support arts/women's wellness causes on Fridays.",
        "lifestyle": "Keep living/working spaces tidy and aesthetic, budget intentionally for comforts (avoid impulse luxury), and invest quality time in relationships.",
        "gemstone": "Diamond or White Sapphire (Opal alt.)",
        "metal": "Silver or Platinum",
    },
    "Saturn": {
        "weekday": "Saturday",
        "hora": "Saturn Hora (morning Sat)",
        "color": "Deep indigo / navy / charcoal",
        "mantra": "Om Pram Preem Praum Sah Shanaischaraya Namaha",
        "mantra_meaning": "I embrace patience, accountability, honest work, and humble service.",
        "mantra_count": "108× on Saturday evenings",
        "dana": "Donate black sesame, mustard oil, footwear, blankets, or support laborers/elderly care on Saturdays.",
        "lifestyle": "Show up early, automate savings and routines, respect people in service roles, accept slow compounding over shortcuts, and protect joint/bone health.",
        "gemstone": "Blue Sapphire (Neelam — trial required!)",
        "metal": "Iron or Silver",
    },
    "Rahu": {
        "weekday": "Saturday",
        "hora": "Rahu Kaal mindfulness / Sat dusk",
        "color": "Smoky blue / slate grey",
        "mantra": "Om Bhram Bhreem Bhraum Sah Rahave Namaha",
        "mantra_meaning": "I stay grounded and discerning amid ambition, novelty, and illusion.",
        "mantra_count": "108× on Saturday evenings",
        "dana": "Donate dark blankets, coconut, or support marginalized/digital-literacy causes on Saturdays.",
        "lifestyle": "Double-check 'too good to be true' deals, limit doomscrolling/stimulants, keep clean digital hygiene, and direct ambition toward ethical innovation.",
        "gemstone": "Hessonite (Gomed — strict caution)",
        "metal": "Silver / Ashtadhatu",
    },
    "Ketu": {
        "weekday": "Tuesday / Thursday",
        "hora": "Early dawn / meditation hour",
        "color": "Earthy ochre / muted brown",
        "mantra": "Om Sram Sreem Sraum Sah Ketave Namaha",
        "mantra_meaning": "I cultivate quiet insight, healthy detachment, and inner clarity.",
        "mantra_count": "108× at dawn",
        "dana": "Donate multi-color blankets, sesame, or support stray animals/spiritual retreats.",
        "lifestyle": "Schedule screen-free solitude, finish loose ends before starting new quests, practice breathwork/meditation, and balance introspection with practical follow-through.",
        "gemstone": "Cat's Eye (Lehsunia — strict caution)",
        "metal": "Silver",
    },
}

PLANET_ROLE_DOMAINS: Dict[str, Dict[str, Any]] = {
    "Sun": {"roles": ["Executive Leadership", "Public Policy / Gov", "Strategic Management", "Medicine / Vitality"], "style": "Autonomous decision-making with clear ownership and visibility."},
    "Moon": {"roles": ["Product Design & UX", "Healthcare / Counseling", "Hospitality & Community", "Media & Storytelling"], "style": "People-centered, intuitive environments that value empathy and flow."},
    "Mars": {"roles": ["Engineering & Hardware", "Operations & Execution", "Sports / Defense / Law", "Entrepreneurship"], "style": "High-agency, fast-moving problem solving with measurable milestones."},
    "Mercury": {"roles": ["Software, Data & Analytics", "Writing & Communications", "Finance, Trading & Audit", "Consulting & Product"], "style": "Analytical, modular, communication-rich roles that reward sharp systems thinking."},
    "Jupiter": {"roles": ["Advisory & Strategy", "Education & Research", "Law, Ethics & Governance", "Wealth Management"], "style": "Mentorship-driven, big-picture visioning and trust-based leadership."},
    "Venus": {"roles": ["Design, Brand & Arts", "Architecture & Luxury", "Partnerships & Diplomacy", "Consumer Products"], "style": "Collaborative, aesthetic, relationship-oriented environments with creative freedom."},
    "Saturn": {"roles": ["Systems Architecture", "Infrastructure & Operations", "Compliance, Risk & Law", "Long-Horizon Investing"], "style": "Structured, disciplined, compounding mastery that builds durable institutions."},
    "Rahu": {"roles": ["AI / Emerging Tech", "Global / Remote Markets", "Growth & Media Scale", "Cross-Border Ventures"], "style": "Unconventional, high-leverage, international or frontier problem spaces."},
    "Ketu": {"roles": ["Deep Research & R&D", "Security / Forensics", "Diagnostics & Precision Craft", "Contemplative / Advisory Work"], "style": "Focused deep-work autonomy requiring high precision and minimal noise."},
}


def _dignity_ok(dig: str) -> bool:
    return dig in ("Exalted", "Moolatrikona", "Own Sign") or "Friend" in dig


def _gem_safety(planet: str, chart: Dict[str, Any]) -> Dict[str, Any]:
    """Classical functional benefic/malefic safety screen for gemstone recommendations."""
    asc_s = chart["houses"]["ascendant"]["sign_id"]
    pd = chart["planets"][planet]
    owned = pd.get("owned_houses", [])
    up = PLANET_UPAYAS[planet]
    st = (chart.get("states") or {}).get(planet, {})

    if planet in ("Rahu", "Ketu"):
        return {
            "planet": planet,
            "gemstone": up["gemstone"],
            "status": "avoid",
            "label": "Avoid / Strict Specialist Review",
            "reason": "Shadow nodes amplify unpredictable tendencies; mantra, lifestyle & charity are strongly preferred over gemstones.",
        }

    is_trine_lagna = any(h in (1, 5, 9) for h in owned)
    is_kendra = any(h in (4, 7, 10) for h in owned)
    is_dusthana_only = bool(owned) and all(h in (6, 8, 12) for h in owned)
    is_maraka = any(h in (2, 7) for h in owned) and not is_trine_lagna
    in_dusthana = (pd.get("house") in (6, 8, 12)) and not is_trine_lagna

    if is_trine_lagna and not in_dusthana:
        tag = "Yogakaraka / Functional Benefic" if (is_kendra and any(h in (5, 9) for h in owned)) else "Lagna / Trikona Lord"
        caution = " Trial-wear for 3–7 days before permanent setting." if planet == "Saturn" else ""
        return {
            "planet": planet,
            "gemstone": f"{up['gemstone']} in {up['metal']}",
            "status": "recommended",
            "label": f"Favorable ({tag})",
            "reason": f"Rules auspicious House(s) {', '.join(f'H{h}' for h in owned)} from {SIGN_NAMES[asc_s]} Lagna.{caution} Treat gemstones strictly as optional cultural practice.",
        }
    if is_dusthana_only or (is_maraka and pd.get("house") in (6, 8, 12)):
        return {
            "planet": planet,
            "gemstone": up["gemstone"],
            "status": "avoid",
            "label": "Avoid Gemstone",
            "reason": f"Rules Dusthana/friction House(s) {', '.join(f'H{h}' for h in owned)} (placed H{pd.get('house')}); strengthening via gemstone may intensify obstacles — use Mantra/Dana instead.",
        }
    if is_maraka:
        return {
            "planet": planet,
            "gemstone": up["gemstone"],
            "status": "caution",
            "label": "Use Caution (Maraka Lordship)",
            "reason": f"Rules H{', H'.join(str(x) for x in owned)} (traditionally Maraka houses). Prefer mantra, charity, and lifestyle alignment first.",
        }
    if st.get("dignity") == "Debilitated" and not is_trine_lagna:
        return {
            "planet": planet,
            "gemstone": up["gemstone"],
            "status": "caution",
            "label": "Review Carefully",
            "reason": f"Currently debilitated in {pd['sign']} (H{pd.get('house')}); verify classical Neecha Bhanga with an experienced Jyotishi before wearing.",
        }
    return {
        "planet": planet,
        "gemstone": up["gemstone"],
        "status": "caution",
        "label": "Neutral / Optional",
        "reason": f"Rules House(s) {', '.join(f'H{h}' for h in owned)}; supportive only when active in Dasha and verified in person.",
    }


def _remedy_card(priority: str, title: str, planet: str, reason: str, chart: Dict[str, Any]) -> Dict[str, Any]:
    up = PLANET_UPAYAS[planet]
    gem = _gem_safety(planet, chart)
    pd = chart["planets"][planet]
    return {
        "id": f"rem-{priority.lower().replace(' ', '-')}-{planet.lower()}",
        "priority": priority,
        "title": title,
        "planet": planet,
        "basis": reason,
        "weekday": up["weekday"],
        "hora": up["hora"],
        "color": up["color"],
        "lifestyle": up["lifestyle"],
        "mantra": {
            "text": up["mantra"],
            "meaning": up["mantra_meaning"],
            "count": up["mantra_count"],
            "timing": f"{up['weekday']} · {up['hora']}",
        },
        "dana": up["dana"],
        "gemstone": gem,
        "placement_summary": f"{planet} in {pd['sign']} (H{pd.get('house')}) · {(chart.get('states') or {}).get(planet, {}).get('dignity', '—')}",
    }


def _wealth_score_and_channels(chart: Dict[str, Any]) -> Dict[str, Any]:
    asc_s = chart["houses"]["ascendant"]["sign_id"]
    planets = chart["planets"]
    states = chart.get("states") or {}
    sb = (chart.get("shadbala") or {}).get("shadbala") or {}
    sav = chart["ashtakavarga"]["sav"]

    def _h_sign(h: int) -> int:
        return (asc_s + h - 1) % 12

    def _lord_score(p: str) -> float:
        base = min(100.0, max(20.0, sb[p]["ratio"] * 66.0)) if p in sb else 55.0
        dig = states.get(p, {}).get("dignity", "")
        if _dignity_ok(dig):
            base += 10.0
        elif dig == "Debilitated":
            base -= 14.0
        if states.get(p, {}).get("is_combust"):
            base -= 10.0
        return max(15.0, min(98.0, base))

    l2 = SIGN_LORDS[_h_sign(2)]
    l5 = SIGN_LORDS[_h_sign(5)]
    l9 = SIGN_LORDS[_h_sign(9)]
    l10 = SIGN_LORDS[_h_sign(10)]
    l11 = SIGN_LORDS[_h_sign(11)]
    l12 = SIGN_LORDS[_h_sign(12)]
    sav2, sav11, sav9, sav5, sav12 = sav[_h_sign(2)], sav[_h_sign(11)], sav[_h_sign(9)], sav[_h_sign(5)], sav[_h_sign(12)]

    # D2 Hora count (Parashari Sun Hora = self-earned drive; Moon Hora = compounding/steady/collaborative)
    d2_placements = chart["vargas"]["vargas"]["D2"]["placements"]
    sun_hora_count = sum(1 for p in SEVEN_PLANETS if d2_placements[p]["sign_id"] == 4)
    moon_hora_count = 7 - sun_hora_count

    # Indu Lagna occupants
    indu = (chart.get("upagrahas_lagnas") or {}).get("special_lagnas", {}).get("Indu Lagna")
    indu_occ = [p for p in planets if indu and planets[p]["sign_id"] == indu["sign_id"]]

    dhana_yogas = [y for y in (chart.get("yogas") or {}).get("yogas", []) if "Dhana" in y["category"] or "Wealth" in y["category"] or "Yogakaraka" in y["name"] or "Raja" in y["category"]]

    score = round(max(25.0, min(97.0, (
        _lord_score(l2) * 0.24
        + _lord_score(l11) * 0.24
        + _lord_score(l9) * 0.16
        + _lord_score(l5) * 0.12
        + ((sav2 + sav11 - 32) * 2.2) * 0.16
        + min(18.0, len(dhana_yogas) * 5.0) * 0.5
    ))))

    # Derive dynamic Income & Wealth Channels
    channels: List[Dict[str, str]] = []
    if planets["Mercury"]["house"] in (1, 2, 5, 10, 11) or l10 == "Mercury" or l2 == "Mercury":
        channels.append({"name": "Analytics, Tech & Advisory", "reason": f"Mercury influences wealth/career axis (H{planets['Mercury']['house']}, rules {', '.join(f'H{x}' for x in planets['Mercury']['owned_houses'])})."})
    if planets["Rahu"]["house"] in (2, 7, 10, 11, 12) or planets[l10]["house"] == 12:
        channels.append({"name": "Foreign, Remote & Digital Scale", "reason": f"Rahu (H{planets['Rahu']['house']}) / 12th house link rewards borderless, online, or international markets."})
    if planets["Jupiter"]["house"] in (1, 2, 5, 9, 10, 11) or l2 == "Jupiter" or l11 == "Jupiter":
        channels.append({"name": "Consulting, Teaching & Asset Compounding", "reason": f"Jupiter (H{planets['Jupiter']['house']}, {states['Jupiter']['dignity']}) supports steady advisory income and long-term investments."})
    if planets["Saturn"]["house"] in (1, 2, 7, 10, 11) or l2 == "Saturn" or l11 == "Saturn":
        channels.append({"name": "Salaried Leadership, Equity & Real Assets", "reason": f"Saturn (H{planets['Saturn']['house']}) rewards patient equity vesting, structured roles, and real-estate/systems equity."})
    if planets["Venus"]["house"] in (1, 2, 4, 7, 10, 11):
        channels.append({"name": "Brand, Design & Partnership Revenue", "reason": f"Venus (H{planets['Venus']['house']}, {states['Venus']['dignity']}) favors creative commerce, client retainers, or aesthetic products."})
    if not channels:
        channels.append({"name": "Skill-Driven Independent & Salaried Mix", "reason": f"Focus on 10th lord {l10} (in H{planets[l10]['house']}) and 11th lord {l11} (in H{planets[l11]['house']})."})

    # Wealth Accelerators & Leaks
    accelerators = [
        f"D2 Hora leans {'self-earned / bold initiative (Sun Hora: ' + str(sun_hora_count) + '/7)' if sun_hora_count >= moon_hora_count else 'collaborative / steady compounding (Moon Hora: ' + str(moon_hora_count) + '/7)'}.",
        f"Stronger gains house: {'11th house (' + str(sav11) + ' SAV)' if sav11 >= sav2 else '2nd house savings (' + str(sav2) + ' SAV)'} — lean into it first.",
    ]
    if indu:
        accelerators.append(f"Indu Lagna sits in {indu['sign']}" + (f" with {', '.join(indu_occ)} amplifying wealth focus." if indu_occ else " (watch transits & lord Dashas activating it)."))

    leaks = []
    if sav12 >= 29 or planets[l12]["house"] in (1, 2, 11):
        leaks.append(f"12th house expenditure pull (SAV {sav12}, lord {l12} in H{planets[l12]['house']}) — automate savings on payday before discretionary spend.")
    if planets[l2]["house"] in (6, 8, 12):
        leaks.append(f"2nd lord {l2} in H{planets[l2]['house']} can create sudden bills or debt/health leakage — hold a 6-month liquid emergency reserve.")
    if planets["Rahu"]["house"] in (2, 5, 8, 11, 12):
        leaks.append(f"Rahu in H{planets['Rahu']['house']} tempts oversized speculative bets — cap high-risk plays to a strict % of net worth.")
    if not leaks:
        leaks.append("Guard against lifestyle creep during high-SAV gain cycles and document partnership money rules in writing.")

    # Next 3 Prosperity Windows from Vimshottari Mahadasha/Antardasha hitting wealth lords!
    wealth_lords = {l2, l5, l9, l11, "Jupiter", "Venus"}
    today_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    windows: List[Dict[str, str]] = []
    for md in (chart.get("dashas") or {}).get("vimshottari", {}).get("mahadashas", []):
        for ad in md.get("antardashas", []):
            if ad["end"] <= today_iso:
                continue
            hit_score = (2 if ad["lord"] in {l2, l11, l9} else 1 if ad["lord"] in wealth_lords else 0) + (1 if md["lord"] in wealth_lords else 0)
            if hit_score >= 2 and _lord_score(ad["lord"]) >= 50 if ad["lord"] in SEVEN_PLANETS else hit_score >= 2:
                windows.append({
                    "period": f"{md['lord']}–{ad['lord']}",
                    "start": ad["start"],
                    "end": ad["end"],
                    "reason": f"{ad['lord']} activates wealth/fortune rulership ({', '.join(f'H{x}' for x in planets[ad['lord']].get('owned_houses', [])) or 'Nodal amplifier'}).",
                })
            if len(windows) >= 3:
                break
        if len(windows) >= 3:
            break

    return {
        "score": score,
        "rating": "High Potential" if score >= 75 else "Strong Compounder" if score >= 62 else "Steady Builder" if score >= 48 else "Needs Structure",
        "basis": f"H2 lord {l2} (SAV {sav2}) · H11 lord {l11} (SAV {sav11}) · H9 lord {l9} (SAV {sav9}) · H5 lord {l5} (SAV {sav5}) · D2 Hora {sun_hora_count}Su/{moon_hora_count}Mo",
        "formula_breakdown": [
            {"label": f"2nd House Savings (Lord {l2})", "value": round(_lord_score(l2))},
            {"label": f"11th House Gains (Lord {l11})", "value": round(_lord_score(l11))},
            {"label": f"9th House Fortune (Lord {l9})", "value": round(_lord_score(l9))},
            {"label": f"5th House Skill/Invest (Lord {l5})", "value": round(_lord_score(l5))},
        ],
        "hora_balance": {"sun_hora": sun_hora_count, "moon_hora": moon_hora_count},
        "indu_lagna": indu["sign"] if indu else None,
        "channels": channels[:4],
        "accelerators": accelerators,
        "leaks": leaks,
        "prosperity_windows": windows,
    }


def _excel_blueprint(chart: Dict[str, Any], active_md: str, active_ad: str) -> Dict[str, Any]:
    asc_s = chart["houses"]["ascendant"]["sign_id"]
    planets = chart["planets"]
    sb = (chart.get("shadbala") or {}).get("shadbala") or {}
    sorted_sb = sorted(SEVEN_PLANETS, key=lambda p: sb[p]["ratio"], reverse=True)
    top_p = sorted_sb[0]
    second_p = sorted_sb[1]

    l10_sign = (asc_s + 9) % 12
    l10 = SIGN_LORDS[l10_sign]
    d10 = chart["vargas"]["vargas"]["D10"]["placements"]
    d10_asc = d10["Ascendant"]["sign"]
    d10_10th_lord = SIGN_LORDS[(d10["Ascendant"]["sign_id"] + 9) % 12]

    karakas = (chart.get("jaimini") or {}).get("karakas_7") or []
    ak = next((k["planet"] for k in karakas if k["code"] == "AK"), top_p)
    amk = next((k["planet"] for k in karakas if k["code"] == "AmK"), l10)

    roles = list(dict.fromkeys(
        PLANET_ROLE_DOMAINS[amk]["roles"][:2]
        + PLANET_ROLE_DOMAINS[l10]["roles"][:2]
        + PLANET_ROLE_DOMAINS[top_p]["roles"][:1]
    ))

    # Work style signal from 1st, 3rd, 10th houses & D10
    work_style = (
        f"Best in roles echoing {amk} (Amatyakaraka) and {top_p} (top Shadbala {sb[top_p]['ratio']}×): "
        + PLANET_ROLE_DOMAINS[top_p]["style"]
    )
    if planets[l10]["house"] in (1, 3, 7, 10, 11):
        mode = "High autonomy, visible ownership, leadership or consulting track"
    else:
        mode = "Deep specialist craft, research/systems leverage, or behind-the-scenes strategic mastery"

    md_h = planets[active_md].get("house")
    ad_h = planets[active_ad].get("house")
    strategy_90 = (
        f"In {active_md}–{active_ad} (H{md_h} & H{ad_h} activated): "
        + ("push for visible deliverables, client/leadership conversations, and documented wins." if ad_h in (1, 3, 10, 11)
           else "prioritize deep upskilling, portfolio building, process tightening, and quiet preparation over flashy launches." if ad_h in (6, 8, 12)
           else "invest in strategic partnerships, mentoring, or steady creative compounding.")
    )
    strategy_12 = (
        f"Over the next 12 months, pair your {top_p} natural edge with D10 Dasamsa ({d10_asc} rising, 10th lord {d10_10th_lord}): "
        f"pick one flagship skill tied to {PLANET_META[amk]['karaka'].split(',')[0].lower()} and ship quarterly proof-of-work."
    )

    return {
        "unfair_advantage": f"{top_p}-led {PLANET_META[top_p]['karaka'].split(',')[0].title()} & {amk} Career Intelligence",
        "unfair_detail": f"Your strongest planet ({top_p}, {sb[top_p]['ratio']}× Shadbala) pairs with Jaimini Amatyakaraka {amk} and Atmakaraka {ak} — giving distinctive leverage when you lead with these strengths instead of forcing generic paths.",
        "basis": f"H10 lord {l10} (H{planets[l10]['house']}) · D10 Asc {d10_asc} (lord {d10_10th_lord}) · AK {ak} / AmK {amk} · Top Shadbala: {top_p} ({sb[top_p]['ratio']}×), {second_p} ({sb[second_p]['ratio']}×)",
        "ideal_roles": roles,
        "work_style": work_style,
        "work_mode": mode,
        "strategy_90_days": strategy_90,
        "strategy_12_months": strategy_12,
    }


def build_playbook(chart: Dict[str, Any], active_md_override: Optional[str] = None, active_ad_override: Optional[str] = None, active_pd_override: Optional[str] = None) -> Dict[str, Any]:
    """Generate the complete 7-section personalized Remedies & Life Playbook."""
    if not chart["meta"]["birth_time_known"] or not chart.get("houses") or not chart.get("shadbala"):
        return {"available": False, "reason": "Exact birth time is required to generate Remedies, Wealth, and Career Playbook insights."}

    planets = chart["planets"]
    states = chart.get("states") or {}
    sb = chart["shadbala"]["shadbala"]
    sav_by_house = chart["ashtakavarga"]["sav_by_house"]
    yogas = (chart.get("yogas") or {}).get("yogas") or []
    doshas = (chart.get("yogas") or {}).get("doshas") or []

    vim_active = (chart.get("dashas") or {}).get("vimshottari", {}).get("active") or {}
    md = active_md_override or vim_active.get("mahadasha") or "Sun"
    ad = active_ad_override or vim_active.get("antardasha") or md
    pd = active_pd_override or vim_active.get("pratyantardasha") or ad

    sorted_sb = sorted(SEVEN_PLANETS, key=lambda p: sb[p]["ratio"], reverse=True)
    strongest = sorted_sb[0]
    weakest = sorted_sb[-1]
    active_doshas = [d for d in doshas if not d["is_cancelled"]]

    # A. Personalized Remedies (Prioritized)
    remedies: List[Dict[str, Any]] = [
        _remedy_card(
            "Priority 1 · Active Dasha",
            f"Active Sub-Period Alignment: {ad} ({md}–{ad})",
            ad,
            f"Currently active {md} MD / {ad} AD / {pd} PD; {ad} occupies H{planets[ad].get('house')} ({planets[ad]['sign']}).",
            chart,
        ),
        _remedy_card(
            "Priority 2 · Weakest Shadbala",
            f"Strengthen Baseline Stamina: {weakest}",
            weakest,
            f"Lowest Shadbala ratio in chart ({sb[weakest]['total_rupas']} Rupas, {sb[weakest]['ratio']}× required); placed H{planets[weakest].get('house')}.",
            chart,
        ),
    ]
    if active_doshas:
        d0 = active_doshas[0]
        dp = d0["planets"][0] if d0.get("planets") else "Saturn"
        remedies.append(
            _remedy_card(
                "Priority 3 · Active Dosha",
                f"Balance {d0['name']}",
                dp,
                f"{d0['name']} active ({d0['reason']}); no full classical cancellation flagged.",
                chart,
            )
        )
    elif md != ad:
        remedies.append(
            _remedy_card(
                "Priority 3 · Mahadasha Pillar",
                f"Major Chapter Anchor: {md}",
                md,
                f"Governing Mahadasha lord {md} shapes multi-year themes from H{planets[md].get('house')} ({planets[md]['sign']}).",
                chart,
            )
        )

    gemstone_matrix = [_gem_safety(p, chart) for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]]

    # High / Low SAV Houses
    power_houses = sorted([h for h in sav_by_house if h["bindus"] >= 30], key=lambda x: -x["bindus"])
    sensitive_houses = sorted([h for h in sav_by_house if h["bindus"] < 25], key=lambda x: x["bindus"])

    # B. What To Do (6 dynamic items)
    dos: List[Dict[str, str]] = [
        {
            "id": f"do-strong-{strongest.lower()}",
            "tag": "Daily Habit",
            "title": f"Lead daily decisions with {strongest} strengths",
            "detail": f"Lean on {PLANET_META[strongest]['karaka'].lower()} — your chart's highest-stamina ally.",
            "basis": f"{strongest} Shadbala Rank #1 ({sb[strongest]['ratio']}× required)",
        },
        {
            "id": f"do-dasha-{md.lower()}-{ad.lower()}",
            "tag": "This Dasha",
            "title": f"Focus sprint goals on House {planets[ad].get('house')} ({HOUSE_SIGNIFICATIONS[planets[ad].get('house', 1) - 1]['theme']})",
            "detail": f"Your active {md}–{ad} Antardasha naturally amplifies H{planets[ad].get('house')} themes — swim with the current.",
            "basis": f"Active {md} MD / {ad} AD · {ad} in {planets[ad]['sign']} H{planets[ad].get('house')}",
        },
        {
            "id": f"do-mantra-{ad.lower()}",
            "tag": "Daily Habit",
            "title": f"Practice {PLANET_UPAYAS[ad]['weekday']} alignment for {ad}",
            "detail": PLANET_UPAYAS[ad]["lifestyle"],
            "basis": f"Active AD lord {ad}",
        },
    ]
    if power_houses:
        ph = power_houses[0]
        dos.append({
            "id": f"do-sav-h{ph['house']}",
            "tag": "Long-Term",
            "title": f"Double down on House {ph['house']} ({HOUSE_SIGNIFICATIONS[ph['house'] - 1]['theme']})",
            "detail": f"High collective Ashtakavarga support means disciplined effort here compounds faster than average.",
            "basis": f"H{ph['house']} ({ph['sign']}) has {ph['bindus']} SAV bindus (≥30)",
        })
    top_yoga = yogas[0] if yogas else None
    if top_yoga:
        dos.append({
            "id": "do-top-yoga",
            "tag": "Long-Term",
            "title": f"Cultivate environments that activate {top_yoga['name']}",
            "detail": top_yoga["effect"],
            "basis": top_yoga["reason"],
        })
    dos.append({
        "id": f"do-sav-review",
        "tag": "This Dasha",
        "title": f"Time major starts inside favorable Tara Bala & Abhijit Muhurta windows",
        "detail": "Use the Panchanga & Muhurta scanner before signing major agreements or launches.",
        "basis": f"Birth Nakshatra: {planets['Moon']['nakshatra']} (Lord {planets['Moon']['nakshatra_lord']})",
    })

    # C. What Not To Do (6 dynamic items)
    donts: List[Dict[str, str]] = [
        {
            "id": f"dont-weak-{weakest.lower()}",
            "tag": "Daily Habit",
            "title": f"Don't over-commit around {weakest} themes without buffer",
            "detail": f"Build margins around {PLANET_META[weakest]['karaka'].lower()} so fatigue doesn't force rushed choices.",
            "basis": f"{weakest} has lowest Shadbala ({sb[weakest]['ratio']}× required)",
        },
        {
            "id": "dont-gemstone-risk",
            "tag": "Long-Term",
            "title": "Don't wear Dusthana-lord or Nodal gemstones out of fear",
            "detail": "Avoid buying expensive stones for 6th/8th/12th lords, Rahu, or Ketu purely to 'fix' anxiety — rely on habits & Dana.",
            "basis": "Classical Parashari functional lordship safety rule",
        },
    ]
    combust_pls = [p for p in SEVEN_PLANETS if states.get(p, {}).get("is_combust")]
    if combust_pls:
        cp = combust_pls[0]
        donts.append({
            "id": f"dont-combust-{cp.lower()}",
            "tag": "Daily Habit",
            "title": f"Don't rush outward announcements tied to {cp} (combust)",
            "detail": f"Review details twice and let clarity settle before committing publicly on {PLANET_META[cp]['karaka'].lower()}.",
            "basis": f"{cp} combust ({states[cp]['sun_separation_deg']}° from Sun ≤ {states[cp]['combust_orb_deg']}° orb)",
        })
    if ad in ("Rahu", "Ketu") or md in ("Rahu", "Ketu"):
        node = ad if ad in ("Rahu", "Ketu") else md
        donts.append({
            "id": f"dont-node-{node.lower()}",
            "tag": "This Dasha",
            "title": f"Don't chase shortcuts or illusions during {node} period",
            "detail": f"{node} magnifies fixation (H{planets[node].get('house')}); verify numbers, contracts, and promises with a trusted advisor.",
            "basis": f"Active {md}–{ad} involves {node} in {planets[node]['sign']} H{planets[node].get('house')}",
        })
    if sensitive_houses:
        sh = sensitive_houses[0]
        donts.append({
            "id": f"dont-sav-h{sh['house']}",
            "tag": "Long-Term",
            "title": f"Don't improvise without structure in House {sh['house']} ({HOUSE_SIGNIFICATIONS[sh['house'] - 1]['theme']})",
            "detail": f"Lower SAV bindus don't mean failure — they simply ask for checklists, patience, and realistic pacing.",
            "basis": f"H{sh['house']} ({sh['sign']}) has {sh['bindus']} SAV bindus (<25)",
        })
    donts.append({
        "id": "dont-fatalism",
        "tag": "Daily Habit",
        "title": "Don't outsource medical, legal, or financial decisions to horoscopes",
        "detail": "Use Jyotisha for self-reflection and timing context — pair it with qualified real-world experts.",
        "basis": "JyotishVeda reliability & ethics boundary",
    })

    # D. Good Things (Strengths, Gifts & Tailwinds)
    strong_allies = [
        {
            "planet": p,
            "summary": f"{p} in {planets[p]['sign']} (H{planets[p].get('house')}) — {states[p]['dignity']}, {sb[p]['ratio']}× Shadbala"
            + (" · Vargottama" if chart["vargas"]["special_flags"][p]["vargottama"] else ""),
            "gift": PLANET_META[p]["karaka"],
        }
        for p in sorted_sb[:3]
    ]

    # E. Bad Things (Challenges, Friction & Watch-Outs)
    low_stamina = [
        {
            "planet": p,
            "ratio": sb[p]["ratio"],
            "dignity": states[p]["dignity"],
            "combust": states[p]["is_combust"],
            "note": f"Extra patience & structure helps in {PLANET_META[p]['karaka'].lower()}.",
            "basis": f"{p} in {planets[p]['sign']} H{planets[p].get('house')} · {sb[p]['total_rupas']}R ({sb[p]['ratio']}×)",
        }
        for p in reversed(sorted_sb)
        if sb[p]["ratio"] < 1.05 or states[p]["dignity"] == "Debilitated" or states[p]["is_combust"]
    ][:4]

    wealth = _wealth_score_and_channels(chart)
    excel = _excel_blueprint(chart, md, ad)

    return {
        "available": True,
        "active_period": {"md": md, "ad": ad, "pd": pd},
        "remedies": remedies,
        "gemstone_matrix": gemstone_matrix,
        "dos": dos[:7],
        "donts": donts[:7],
        "strengths": {
            "yogas": yogas,
            "allies": strong_allies,
            "power_houses": [
                {"house": h["house"], "sign": h["sign"], "bindus": h["bindus"], "theme": HOUSE_SIGNIFICATIONS[h["house"] - 1]["theme"]}
                for h in power_houses
            ],
        },
        "challenges": {
            "low_stamina": low_stamina,
            "doshas": doshas,
            "sensitive_houses": [
                {"house": h["house"], "sign": h["sign"], "bindus": h["bindus"], "theme": HOUSE_SIGNIFICATIONS[h["house"] - 1]["theme"]}
                for h in sensitive_houses
            ],
        },
        "wealth": wealth,
        "excel": excel,
        "teaser_top_3": [
            {"type": "Do", "text": dos[0]["title"], "basis": dos[0]["basis"]},
            {"type": "Remedy", "text": f"{PLANET_UPAYAS[ad]['weekday']} alignment for {ad} ({md}–{ad})", "basis": remedies[0]["basis"]},
            {"type": "Avoid", "text": donts[0]["title"], "basis": donts[0]["basis"]},
        ],
    }
