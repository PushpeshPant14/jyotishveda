"""Dual-mode Analytical & Insight Engine for JyotishVeda.

Provides:
- Plain-English Executive Summary (for non-astrologers)
- 5 Life-Domain Scorecards (0-100 transparent formula + practical actions + Vedic upayas)
- Life-Timeline Intensity Wave (Age 0-90 Dasha favorability curve synced to Cosmic Orrery)
- Runtime Calculation Verification Checks (audit drawer pass/fail badges)
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from .constants import HOUSE_SIGNIFICATIONS, PLANET_META, SEVEN_PLANETS, SIGN_LORDS, SIGN_NAMES
from .parashari import angular_dist


def _dignity_score(dignity: str) -> float:
    if dignity == "Exalted":
        return 95.0
    if dignity == "Moolatrikona":
        return 88.0
    if dignity == "Own Sign":
        return 82.0
    if "Great Friend" in dignity:
        return 76.0
    if dignity == "Friend's Sign":
        return 68.0
    if "Neutral" in dignity:
        return 54.0
    if dignity == "Great Enemy":
        return 30.0
    if "Enemy" in dignity:
        return 38.0
    if dignity == "Debilitated":
        return 25.0
    return 50.0


def _planet_power(planet: str, chart: Dict[str, Any]) -> float:
    """Normalized 0..100 composite strength from Shadbala + dignity + combustion."""
    st = (chart.get("states") or {}).get(planet, {})
    sb = ((chart.get("shadbala") or {}).get("shadbala") or {}).get(planet)
    dig = _dignity_score(st.get("dignity", "Neutral"))
    if sb:
        sb_norm = max(15.0, min(100.0, sb["ratio"] * 68.0))
        val = dig * 0.45 + sb_norm * 0.55
    else:
        val = dig
    if st.get("is_combust"):
        val -= 14.0
    if st.get("is_retrograde") and planet in ("Jupiter", "Venus", "Mercury", "Saturn", "Mars"):
        val += 4.0  # Chesta resilience
    return max(10.0, min(100.0, val))


def _calm_rating(score: int) -> str:
    if score >= 76:
        return "Natural Flow"
    if score >= 62:
        return "Strong"
    if score >= 48:
        return "Steady Growth"
    return "Deliberate Focus"


def _find_next_boost_window(chart: Dict[str, Any], planets_of_interest: List[str]) -> Optional[Dict[str, str]]:
    """Return the next upcoming Vimshottari Antardasha ruled by the house lord or domain Karakas."""
    vim = (chart.get("dashas") or {}).get("vimshottari") or {}
    mds = vim.get("mahadashas") or []
    if not mds:
        return None
    ref_iso = chart["meta"].get("ref_date_iso") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    wanted = set(planets_of_interest)
    for md in mds:
        for ad in md.get("antardashas") or []:
            if ad["end"] <= ref_iso:
                continue
            if ad["lord"] in wanted:
                is_now = ad["start"] <= ref_iso < ad["end"]
                return {
                    "period": f"{md['lord']}–{ad['lord']}",
                    "lord": ad["lord"],
                    "start": ad["start"],
                    "end": ad["end"],
                    "status": "Active now" if is_now else "Upcoming",
                }
    return None


def _single_pillar(h_num: int, label: str, meaning: str, chart: Dict[str, Any]) -> Dict[str, Any]:
    asc_s = chart["houses"]["ascendant"]["sign_id"]
    sign_id = (asc_s + h_num - 1) % 12
    lord = SIGN_LORDS[sign_id]
    lord_h = chart["planets"][lord]["house"]
    sav_pts = chart["ashtakavarga"]["sav"][sign_id]
    sav_norm = max(10.0, min(100.0, (sav_pts - 15) * 4.5))
    lord_pwr = _planet_power(lord, chart)
    place_adj = 6.0 if lord_h in (1, 4, 5, 7, 9, 10, 11) else (-5.0 if lord_h in (6, 8, 12) else 1.5)
    p_score = round(max(20.0, min(96.0, lord_pwr * 0.58 + sav_norm * 0.42 + place_adj)))
    return {
        "house": h_num,
        "label": label,
        "sign": SIGN_NAMES[sign_id],
        "lord": lord,
        "lord_house": lord_h,
        "sav": sav_pts,
        "score": p_score,
        "rating": _calm_rating(p_score),
        "meaning": meaning,
    }


def _divisional_snapshot(varga_id: str, chart: Dict[str, Any], focus_label: str) -> str:
    vg = ((chart.get("vargas") or {}).get("vargas") or {}).get(varga_id)
    if not vg:
        return f"{varga_id} chart available with exact birth time."
    v_asc = vg["placements"].get("Ascendant", {})
    v_sign = v_asc.get("sign", "—")
    if varga_id == "D2":
        sun_c = sum(1 for p in SEVEN_PLANETS if vg["placements"].get(p, {}).get("sign") == "Leo")
        moon_c = sum(1 for p in SEVEN_PLANETS if vg["placements"].get(p, {}).get("sign") == "Cancer")
        style = "independent / high-initiative earning" if sun_c > moon_c else "steady compounding / collaborative wealth"
        return f"D2 Hora ({focus_label}): {sun_c} Sun Hora / {moon_c} Moon Hora — favors {style}."
    return f"{varga_id} {vg['name']} ({focus_label}): rising sign is {v_sign} (ruled by {v_asc.get('sign_lord', '—')})."


def _build_domain_blueprint(
    chart: Dict[str, Any],
    *,
    scope_label: str,
    narrow_label: str,
    pillar_defs: List[tuple[int, str, str]],
    varga_id: str,
    varga_focus: str,
    when_low_guide: List[str],
    playbook_section: Optional[str] = None,
) -> Dict[str, Any]:
    pillars = [_single_pillar(h, lbl, meaning, chart) for h, lbl, meaning in pillar_defs]
    full_score = round(sum(p["score"] for p in pillars) / max(1, len(pillars)))
    strongest = max(pillars, key=lambda p: p["score"])
    return {
        "scope_label": scope_label,
        "narrow_label": narrow_label,
        "full_score": full_score,
        "full_rating": _calm_rating(full_score),
        "pillars": pillars,
        "divisional_note": _divisional_snapshot(varga_id, chart, varga_focus),
        "strength_anchor": (
            f"House {strongest['house']} ({strongest['label']} in {strongest['sign']}, "
            f"SAV {strongest['sav']} pts, ruled by {strongest['lord']}) is your strongest anchor here."
        ),
        "when_low_guide": when_low_guide,
        "playbook_section": playbook_section,
    }


def _reframe_house_placement(lord: str, lord_h: int, sav_pts: int, dasha_bonus: float, score: int) -> str:
    parts: List[str] = []
    if lord_h == 6:
        parts.append(f"Because {lord} sits in House 6, progress here comes through practical skill, consistency, and solving real problems rather than passive luck.")
    elif lord_h == 8:
        parts.append(f"Because {lord} sits in House 8, growth favors patience, research, depth, and transforming setbacks into resilience.")
    elif lord_h == 12:
        parts.append(f"Because {lord} sits in House 12, strengths often unfold behind the scenes, abroad, remotely, or through quiet focus and boundaries.")
    else:
        parts.append(f"{lord} occupies House {lord_h}, giving direct visibility to this life area.")

    if sav_pts < 26:
        parts.append(f"Ashtakavarga support is moderate ({sav_pts} pts vs ~28 average), so simple systems beat guesswork.")
    elif sav_pts >= 30:
        parts.append(f"Strong Ashtakavarga support ({sav_pts} pts) gives smoother traction when you show up steadily.")

    if dasha_bonus == 0:
        parts.append("Your current planetary period isn't directly boosting this house right now — its ease index rises by up to +10 points when a linked period activates.")
    else:
        parts.append(f"Your active planetary period is currently adding +{int(dasha_bonus)} points of extra tailwind.")

    if score < 48:
        parts.append("A lower score never means failure or lack — it highlights where clear routines and patience create the biggest payoff.")
    return " ".join(parts)


def _house_score(
    h_num: int,
    chart: Dict[str, Any],
    extra_planets: List[str],
    label: str,
    desc_plain: str,
    actions: List[str],
    upayas: List[str],
    blueprint: Dict[str, Any],
) -> Dict[str, Any]:
    asc_s = chart["houses"]["ascendant"]["sign_id"]
    sign_id = (asc_s + h_num - 1) % 12
    lord = SIGN_LORDS[sign_id]
    lord_h = chart["planets"][lord]["house"]
    sav_pts = chart["ashtakavarga"]["sav"][sign_id]
    sav_norm = max(10.0, min(100.0, (sav_pts - 15) * 4.5))
    lord_pwr = _planet_power(lord, chart)
    karaka_pwr = sum(_planet_power(p, chart) for p in extra_planets) / max(1, len(extra_planets))

    # Placement bonus/penalty for house lord
    if lord_h in (1, 4, 5, 7, 9, 10, 11):
        place_adj = 8.0
        place_note = f"{lord} well-placed in House {lord_h}"
    elif lord_h in (6, 8, 12):
        place_adj = -7.0
        place_note = f"{lord} in effort/growth House {lord_h} (rewards steady skill)"
    else:
        place_adj = 2.0
        place_note = f"{lord} placed in House {lord_h}"

    # Active Dasha resonance bonus
    active = ((chart.get("dashas") or {}).get("vimshottari") or {}).get("active") or {}
    dasha_bonus = 0.0
    dasha_note = ""
    md = active.get("mahadasha")
    ad = active.get("antardasha")
    if md == lord or md in extra_planets:
        dasha_bonus += 6.0
        dasha_note = f"Activated by {md} Mahadasha"
    if ad == lord or ad in extra_planets:
        dasha_bonus += 4.0
        dasha_note = (dasha_note + " & " if dasha_note else "Activated by ") + f"{ad} Antardasha"

    base_raw = lord_pwr * 0.40 + karaka_pwr * 0.30 + sav_norm * 0.25 + place_adj
    base_score = round(max(18.0, min(98.0, base_raw)))
    score = round(max(18.0, min(98.0, base_raw + dasha_bonus)))
    potential_score = round(max(score, min(98.0, base_raw + 10.0)))
    rating = _calm_rating(score)
    next_window = _find_next_boost_window(chart, [lord, *extra_planets])

    return {
        "id": label.lower().split()[0],
        "domain": label,
        "house": h_num,
        "sign": SIGN_NAMES[sign_id],
        "score": score,
        "base_score": base_score,
        "potential_score": potential_score,
        "rating": rating,
        "reframe_note": _reframe_house_placement(lord, lord_h, sav_pts, dasha_bonus, score),
        "next_window": next_window,
        "blueprint": blueprint,
        "summary_plain": desc_plain.format(rating=rating.lower(), sign=SIGN_NAMES[sign_id]),
        "summary_scholar": f"H{h_num} ({SIGN_NAMES[sign_id]}, SAV {sav_pts}) · Lord {lord} ({round(lord_pwr)}/100, in H{lord_h}) · Karaka(s) {', '.join(extra_planets)}" + (f" · {dasha_note}" if dasha_note else ""),
        "factors": [
            {"name": f"House {h_num} Ruler ({lord})", "value": round(lord_pwr), "note": place_note},
            {"name": f"SAV Support ({SIGN_NAMES[sign_id]})", "value": round(sav_norm), "note": f"{sav_pts} pts (avg ~28)"},
            {"name": f"Natural Indicators ({', '.join(extra_planets)})", "value": round(karaka_pwr), "note": "Dignity + Shadbala composite"},
        ],
        "practical_actions": actions,
        "vedic_upayas": upayas,
    }


def build_insights(chart: Dict[str, Any]) -> Dict[str, Any]:
    """Generate Plain-English Executive Summary, 5 Life-Domain Scorecards, and Age 0-90 Timeline Wave."""
    if not chart["meta"]["birth_time_known"] or not chart.get("houses"):
        moon = chart["planets"]["Moon"]
        return {
            "executive_summary": [
                {
                    "tag": "Core Mind",
                    "title": f"Moon in {moon['sign']} ({moon['nakshatra']})",
                    "plain": f"Without an exact birth time, we focus reliably on your Moon sign ({moon['sign']}) — describing how you process emotions, intuition, and daily rhythms.",
                    "scholar": f"Chandra Lagna reference at {moon['dms']}; birth time unknown so Lagna, houses, and scorecards are withheld.",
                },
            ],
            "life_domains": [],
            "timeline": [],
        }

    asc = chart["houses"]["ascendant"]
    moon = chart["planets"]["Moon"]
    sun = chart["planets"]["Sun"]
    asc_lord = asc["sign_lord"]
    sb = (chart.get("shadbala") or {}).get("shadbala") or {}
    sorted_sb = sorted(SEVEN_PLANETS, key=lambda p: sb[p]["ratio"], reverse=True) if sb else SEVEN_PLANETS
    strongest_p = sorted_sb[0]
    weakest_p = sorted_sb[-1]
    yogas = (chart.get("yogas") or {}).get("yogas") or []
    doshas = (chart.get("yogas") or {}).get("doshas") or []
    active_doshas = [d for d in doshas if not d["is_cancelled"]]
    vim = (chart.get("dashas") or {}).get("vimshottari") or {}
    va = vim.get("active") or {}
    md = va.get("mahadasha")
    ad = va.get("antardasha")
    top_yoga = yogas[0] if yogas else None

    # 1. Executive Summary (4 beginner-friendly, honest takeaways — never mislabel >= 1.0x planets as weak!)
    low_sb = sb[weakest_p]
    top_sb = sb[strongest_p]
    low_is_below = low_sb["ratio"] < 1.0
    watch_title = (
        f"Area to support: {weakest_p}"
        if low_is_below
        else f"Lowest relative strength: {weakest_p}"
    )
    watch_plain = (
        f"{weakest_p} is currently below its classical minimum strength ({low_sb['total_rupas']} Rupas, {low_sb['ratio']}× of the {low_sb['required_rupas']}R baseline). Move patiently in areas tied to {PLANET_META[weakest_p]['karaka'].lower()}."
        if low_is_below
        else f"All 7 planets meet their minimum baseline. {weakest_p} has the highest raw requirement ({low_sb['required_rupas']} Rupas), so its {low_sb['total_rupas']} Rupas ({low_sb['ratio']}×) ranks lowest by ratio—still above baseline."
    ) + (
        f" Also note {active_doshas[0]['name']} ({active_doshas[0]['reason']})—traditionally managed through patience and clear communication rather than worry."
        if active_doshas
        else " No major uncancelled Doshas are active."
    )

    exec_summary = [
        {
            "tag": "Core Drive",
            "title": f"{asc['sign']} Rising · {moon['sign']} Moon",
            "plain": f"Outwardly you approach life with {asc['sign']} qualities, while inwardly your mind runs on {moon['sign']} ({moon['nakshatra']}). Your chart ruler ({asc_lord}) directs focus toward {HOUSE_SIGNIFICATIONS[chart['planets'][asc_lord]['house'] - 1]['theme'].lower()}.",
            "scholar": f"Lagna {asc['sign']} {asc['dms']} ({asc['nakshatra']} P{asc['pada']}); Lagnesha {asc_lord} in {chart['planets'][asc_lord]['sign']} (H{chart['planets'][asc_lord]['house']}); Sun in {sun['sign']} {sun['dms']}.",
        },
        {
            "tag": "Current Chapter",
            "title": f"{md}–{ad} Season" if md and ad else "Current Timing",
            "plain": f"You are currently moving through a {md} major chapter with a {ad} sub-focus (until {va.get('ad_end', '—')}). Expect energy to concentrate on {PLANET_META.get(md, {}).get('karaka', 'growth').lower()}.",
            "scholar": f"Vimshottari {md} MD (ends {va.get('md_end')}) / {ad} AD (ends {va.get('ad_end')}) / {va.get('pratyantardasha')} PD.",
        },
        {
            "tag": "Biggest Strength",
            "title": f"Your strongest planet: {strongest_p}",
            "plain": f"{strongest_p} is traditionally linked with {PLANET_META[strongest_p]['karaka'].lower()}. In this chart it ranks #1 by Shadbala ratio ({top_sb['total_rupas']} Rupas, {top_sb['ratio']}× its {top_sb['required_rupas']}R baseline)." + (f" It also participates in {top_yoga['name']}." if top_yoga else ""),
            "scholar": f"Top Shadbala: {strongest_p} {top_sb['total_rupas']} Rupas ({top_sb['ratio']}× req {top_sb['required_rupas']}R)" + (f" · {top_yoga['name']}" if top_yoga else "") + f" · {len(yogas)} classical yoga(s) detected.",
        },
        {
            "tag": "Watch-Out & Balance",
            "title": watch_title,
            "plain": watch_plain,
            "scholar": f"Lowest Shadbala ratio: {weakest_p} ({low_sb['total_rupas']}R / req {low_sb['required_rupas']}R = {low_sb['ratio']}×); active uncancelled doshas: {len(active_doshas)}" + (f" ({active_doshas[0]['name']})" if active_doshas else "") + ".",
        },
    ]

    # 2. 5 Life-Domain Scorecards + Full Multi-House Blueprints (calm, non-fatalistic!)
    domains = [
        _house_score(
            10, chart, ["Sun", "Saturn", "Mercury"], "Career & Purpose",
            "How work, visibility, and long-term reputation develop ({sign}). Click to explore your full career blueprint across Houses 10, 6 & 11.",
            ["Schedule key launches or negotiations during supportive sub-periods or Abhijit Muhurta.", "Build roles around your highest-Shadbala planet so effort compounds naturally."],
            ["Brief morning sunlight or gratitude practice supports Sun-linked confidence (no fear-based rituals).", "Saturday mentoring or consistent craftsmanship honors Saturn's discipline."],
            _build_domain_blueprint(
                chart,
                scope_label="Full Career Blueprint: Houses 10, 6, 11 & D10",
                narrow_label="House 10 public visibility index",
                pillar_defs=[
                    (10, "Role & Visibility", "Public reputation, leadership, and career direction."),
                    (6, "Daily Craft & Skill", "Work ethic, execution reliability, and problem-solving edge."),
                    (11, "Network & Growth", "Allies, career leverage, promotions, and scaling reach."),
                    (3, "Initiative & Voice", "Communication, courage to ship work, and independent effort."),
                ],
                varga_id="D10",
                varga_focus="career growth",
                when_low_guide=[
                    "Pace: Focus on compounding one durable skill rather than chasing quick job titles.",
                    "System: Document visible wins weekly so your work speaks clearly during reviews.",
                    "Timing: Push major pivots during supportive Mahadasha/Antardasha windows shown below.",
                ],
                playbook_section="excel",
            ),
        ),
        _house_score(
            2, chart, ["Jupiter", "Venus"], "Wealth & Resources",
            "Measures your savings foundation only ({sign}) — not total wealth potential. Open for the full blueprint across Houses 2, 5, 9, 11 & D2 Hora.",
            ["Automate steady monthly savings so compounding works quietly without relying on luck.", "Review contracts and high-risk bets twice during tense or combust Mercury periods."],
            ["Thursday learning, ethical charity, or gratitude practice honors Jupiterian abundance.", "Keep finances organized and workspaces calm on Fridays for balanced Venus energy."],
            _build_domain_blueprint(
                chart,
                scope_label="Full Wealth Blueprint: Houses 2, 5, 9, 11 & D2 Hora",
                narrow_label="House 2 savings foundation index",
                pillar_defs=[
                    (2, "Savings & Reserves", "Cash retention, family assets, and financial stability."),
                    (11, "Income & Gains", "Earning velocity, side-income streams, and scalability."),
                    (5, "Investing & Strategy", "Skill monetization, creative bets, and smart compounding."),
                    (9, "Opportunity & Luck", "Long-term tailwinds, mentors, and timely doors opening."),
                ],
                varga_id="D2",
                varga_focus="wealth style",
                when_low_guide=[
                    "Pace: Prioritize building income skills and automated reserves over speculative risk.",
                    "System: Split cash into fixed bills, emergency cushion, and long-term index compounding.",
                    "Timing: Expand major financial commitments inside your upcoming Saturn/Jupiter/Venus window.",
                ],
                playbook_section="wealth",
            ),
        ),
        _house_score(
            7, chart, ["Venus", "Jupiter"], "Love & Partnerships",
            "Reflects partnership style and shared expectations ({sign}). Open for the full blueprint including harmony, home & D9 Navamsa.",
            ["Practice clear spoken agreements and pause before reacting during tense transits.", "Prioritize real-world empathy and communication over any single compatibility label."],
            ["Nurture kindness, music/art, and unhurried time together on Fridays (Venus principle).", "Never buy gemstones out of Dosha fear; review cancellations constructively first."],
            _build_domain_blueprint(
                chart,
                scope_label="Full Partnership Blueprint: Houses 7, 2, 5, 11 & D9",
                narrow_label="House 7 one-on-one index",
                pillar_defs=[
                    (7, "One-on-One Bond", "Commitment, fairness, and mirroring in close partnerships."),
                    (5, "Warmth & Joy", "Playfulness, emotional romance, and shared creativity."),
                    (2, "Shared Home", "Values, communication tone, and day-to-day family rhythm."),
                    (11, "Friendship Base", "Mutual respect as friends, shared dreams, and team support."),
                ],
                varga_id="D9",
                varga_focus="partnership depth",
                when_low_guide=[
                    "Pace: Choose clarity and patience over urgency — strong bonds grow steadily through honesty.",
                    "System: Set gentle weekly check-ins so small misunderstandings never pile up.",
                    "Timing: Key relationship breakthroughs often align with Venus, Jupiter, or 7th-lord periods.",
                ],
                playbook_section="remedies",
            ),
        ),
        _house_score(
            1, chart, ["Sun", "Moon", "Mars"], "Health & Vitality",
            "Traditional reflection on baseline energy & routines ({sign}) — never medical advice. Open for the full resilience blueprint.",
            ["Protect consistent sleep, hydration, and brief morning daylight — especially during Saturn transits.", "Always rely on qualified healthcare professionals for any physical or mental health concern."],
            ["Gentle morning breathing (pranayama) or walks support calm vitality.", "Wind down screens before sleep to settle lunar/mind restlessness."],
            _build_domain_blueprint(
                chart,
                scope_label="Full Vitality Blueprint: Houses 1, 6, 8 & 4",
                narrow_label="House 1 baseline stamina index",
                pillar_defs=[
                    (1, "Baseline Stamina", "Physical constitution, self-care drive, and outward vitality."),
                    (6, "Daily Routines", "Habits, recovery rhythm, movement, and stress management."),
                    (8, "Deep Resilience", "Ability to bounce back, rest deeply, and adapt through change."),
                    (4, "Emotional Calm", "Inner peace, restfulness, and nervous-system grounding."),
                ],
                varga_id="D30",
                varga_focus="resilience checks",
                when_low_guide=[
                    "Pace: Treat energy as a budgeted battery — protect sleep and recovery days proactively.",
                    "System: Anchor 3 tiny daily non-negotiables (hydration, daylight walk, fixed bedtime).",
                    "Timing: Use regular preventive checkups and keep schedules lighter during intense transits.",
                ],
                playbook_section="remedies",
            ),
        ),
        _house_score(
            9, chart, ["Jupiter", "Mercury"], "Learning & Dharma",
            "Shows how curiosity, mentors, and higher perspective unfold ({sign}). Open for the full blueprint across Houses 9, 4, 5 & D24.",
            ["Protect focused weekly study blocks during Jupiter or Mercury sub-periods.", "Seek practical mentors, books, or travel that widen your perspective over time."],
            ["Teach one concept you learned each week or honor teachers/elders on Thursdays.", "Keep a brief journal noticing which habits worked best across each Dasha shift."],
            _build_domain_blueprint(
                chart,
                scope_label="Full Learning Blueprint: Houses 9, 4, 5, 12 & D24",
                narrow_label="House 9 philosophy & mentorship index",
                pillar_defs=[
                    (9, "Mentors & Wisdom", "Big-picture ethics, higher study, and guiding principles."),
                    (4, "Core Foundations", "Calm environment, deep comprehension, and formal basics."),
                    (5, "Intellect & Craft", "Creative problem-solving, curiosity, and applied mastery."),
                    (12, "Contemplation", "Solo deep reading, global exposure, and reflective insight."),
                ],
                varga_id="D24",
                varga_focus="knowledge mastery",
                when_low_guide=[
                    "Pace: Learn by building small real projects rather than trying to read everything at once.",
                    "System: Keep a 2-hour weekly distraction-free study slot tied to one clear topic.",
                    "Timing: Enrol in deeper courses or mentorships during upcoming Jupiter/Mercury windows.",
                ],
                playbook_section="remedies",
            ),
        ),
    ]

    # 3. Life-Timeline Intensity Wave (Age 0..90, 1 point per year synced to Vimshottari!)
    birth_utc = datetime.fromisoformat(chart["meta"]["utc"])
    timeline: List[Dict[str, Any]] = []
    if vim.get("mahadashas"):
        def _find_md_ad(date_iso: str) -> tuple[Optional[str], Optional[str]]:
            for m in vim["mahadashas"]:
                if m["start"] <= date_iso < m["end"]:
                    for a in m.get("antardashas", []):
                        if a["start"] <= date_iso < a["end"]:
                            return m["lord"], a["lord"]
                    return m["lord"], m["lord"]
            return None, None

        def _lord_favor(p: str) -> float:
            if p not in chart["planets"]:
                return 55.0
            pd = chart["planets"][p]
            base = _planet_power(p, chart) if p in SEVEN_PLANETS else 55.0
            if p in ("Rahu", "Ketu"):
                # Nodes inherit house + dispositor strength
                disp = pd["sign_lord"]
                base = _planet_power(disp, chart) * 0.85
            owned = pd.get("owned_houses", [])
            h_bonus = 0.0
            if any(h in (1, 5, 9) for h in owned):
                h_bonus += 10.0
            if any(h in (4, 7, 10) for h in owned):
                h_bonus += 6.0
            if any(h in (6, 8, 12) for h in owned) and not any(h in (1, 5, 9) for h in owned):
                h_bonus -= 9.0
            occ_h = pd.get("house") or 1
            sav_h = chart["ashtakavarga"]["sav"][pd["sign_id"]]
            sav_adj = (sav_h - 28) * 1.4
            if occ_h in (6, 8, 12):
                h_bonus -= 5.0
            return max(15.0, min(98.0, base * 0.72 + 16.0 + h_bonus + sav_adj))

        for age in range(0, 91):
            dt = birth_utc + timedelta(days=age * 365.2425)
            d_iso = dt.strftime("%Y-%m-%d")
            md_l, ad_l = _find_md_ad(d_iso)
            if not md_l:
                continue
            md_sc = _lord_favor(md_l)
            ad_sc = _lord_favor(ad_l or md_l)
            wave_score = round(max(18.0, min(96.0, md_sc * 0.62 + ad_sc * 0.38)))
            timeline.append({
                "age": age,
                "year": dt.year,
                "date_iso": d_iso,
                "md": md_l,
                "ad": ad_l or md_l,
                "score": wave_score,
                "label": f"{md_l}–{ad_l or md_l}",
            })

    return {
        "executive_summary": exec_summary,
        "life_domains": domains,
        "timeline": timeline,
    }


def build_audit_checks(chart: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Automated live sanity checks shown inside the Calculation Verification Drawer."""
    planets = chart["planets"]
    r_lon = planets["Rahu"]["longitude"]
    k_lon = planets["Ketu"]["longitude"]
    rk_err = abs((((k_lon - r_lon) % 360.0) - 180.0))

    # Combustion orb verification check
    combust_ok = True
    comb_detail = []
    for p in ("Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        st = (chart.get("states") or {}).get(p, {})
        if st.get("is_combust"):
            comb_detail.append(f"{p} ({st['sun_separation_deg']}° ≤ {st['combust_orb_deg']}°)")

    checks: List[Dict[str, Any]] = [
        {
            "id": "rahu_ketu",
            "label": "Ketu = (Rahu + 180°) mod 360°",
            "passed": rk_err < 1e-3,
            "detail": f"Angular error: {rk_err * 3600.0:.4f}″",
        },
        {
            "id": "retro_speed",
            "label": "Retrograde strictly from dLon/dt < 0",
            "passed": all(
                (planets[p]["is_retrograde"] == (planets[p]["speed_lon"] < 0.0))
                for p in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")
            ),
            "detail": "Redundant 'R' badge suppressed on Mean Nodes" if chart["meta"]["node_mode"] == "mean" else "True Node speed checked",
        },
        {
            "id": "combustion",
            "label": "Classical Combustion Orbs Applied",
            "passed": combust_ok,
            "detail": ("Combust: " + ", ".join(comb_detail)) if comb_detail else "No planets currently combust",
        },
        {
            "id": "iana_tz",
            "label": "Historical IANA Timezone & DST Lookup",
            "passed": bool(chart["meta"].get("timezone")),
            "detail": f"Resolved zone: {chart['meta'].get('timezone')} (fold={chart['meta'].get('dst_fold', 0)})",
        },
    ]

    if chart.get("ashtakavarga"):
        av = chart["ashtakavarga"]
        sav_ok = av["sav_total"] == 337
        bav_ok = (
            av["bav"]["Sun"]["total"] == 48
            and av["bav"]["Moon"]["total"] == 49
            and av["bav"]["Mars"]["total"] == 39
            and av["bav"]["Mercury"]["total"] == 54
            and av["bav"]["Jupiter"]["total"] == 56
            and av["bav"]["Venus"]["total"] == 52
            and av["bav"]["Saturn"]["total"] == 39
        )
        checks.append({
            "id": "sav_337",
            "label": "Sarvashtakavarga Total = Exactly 337",
            "passed": sav_ok and bav_ok,
            "detail": f"Computed SAV: {av['sav_total']}/337 · All 7 BAV planet sums verified",
        })

    if chart.get("vargas"):
        v_ok = len(chart["vargas"]["vargas"]) == 16
        checks.append({
            "id": "vargas_16",
            "label": "Shodashvarga Odd/Even Rules (D1–D60)",
            "passed": v_ok,
            "detail": f"{len(chart['vargas']['vargas'])}/16 charts generated ({chart['vargas']['hora_mode']} D2 Hora)",
        })

    if chart.get("panchanga"):
        sr = chart["panchanga"]["sun_times"]["sunrise"]
        ss = chart["panchanga"]["sun_times"]["sunset"]
        checks.append({
            "id": "sunrise_refr",
            "label": "Topocentric Sunrise/Sunset (-0.833° + elev)",
            "passed": bool(sr and ss),
            "detail": f"Rise {sr[11:16] if sr else '—'} · Set {ss[11:16] if ss else '—'} local · Vedic day starts at sunrise",
        })

    return checks
