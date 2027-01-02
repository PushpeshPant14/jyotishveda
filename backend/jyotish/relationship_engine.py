"""Deterministic Inter-Chart Relationship Analysis Engine.

Powers:
- Bespoke (planet, house) overlay interpretations across Plain | Balanced | Scholar depths
- Pair × polarity inter-chart aspect meanings (both Degree/Tajika & sign-based Vedic Graha Drishti)
- Cross-chart Vedic Planetary Yogas & Pressure Patterns (Positive | Mixed | Challenging)
- Mutual Life-Domain Impact Matrix (A→B & B→A) adapted to Romance | Co-Founder | Friendship
- Concrete Jaimini Darakaraka, Upapada Lagna (UL) + 2nd from UL, and D9 Venus/Jupiter dignity
- 5-Year Dual-Track Vimshottari Dasha & Sade Sati Sync Timeline
- Transparent Score Drivers for the 6 Relationship Dimensions
- Bidirectional Nakshatra Tara-Bala Cross-Check & Composite Midpoint Snapshot
- Chart-Driven Key Alignment Conversations tagged with exact source triggers
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

from .constants import HOUSE_SIGNIFICATIONS, NAKSHATRAS, SIGN_LORDS, SIGN_NAMES, SIGNS
from .parashari import angular_dist

FOCUS_PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
ALL_PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
TARA_NAMES = {
    1: ("Janma", "Mirror / sensitive"),
    2: ("Sampat", "Resourceful / supportive"),
    3: ("Vipat", "Friction / caution"),
    4: ("Kshema", "Comfort / protective"),
    5: ("Pratyari", "Testing / opposition"),
    6: ("Sadhaka", "Achievement / progress"),
    7: ("Naidhana", "Intense / reset"),
    8: ("Mitra", "Warm friendship"),
    9: ("Parama Mitra", "Deep natural ally"),
}
BENEFICS = {"Jupiter", "Venus", "Moon", "Mercury"}
HARD_MALEFICS = {"Saturn", "Mars", "Rahu", "Ketu"}

HOUSE_DOMAIN = {
    1: "identity and presence", 2: "values, speech, and savings", 3: "communication and initiative",
    4: "home, security, and emotional roots", 5: "romance, creativity, and judgment",
    6: "daily routines, work habits, and conflict", 7: "one-on-one partnership and agreements",
    8: "deep trust, shared vulnerabilities, and change", 9: "beliefs, mentorship, and fortune",
    10: "career, reputation, and public goals", 11: "shared networks, ambitions, and gains",
    12: "private rest, solitude, and unconscious patterns",
}

PLANET_TRAIT = {
    "Sun": ("visibility and leadership", "authority friction or ego sensitivity"),
    "Moon": ("emotional attentiveness and care", "moodiness or shifting reassurance needs"),
    "Mars": ("drive, candor, and courage", "impatience, bluntness, or territorial friction"),
    "Mercury": ("clarity, dialogue, and agility", "over-analysis or talking past each other"),
    "Jupiter": ("wisdom, generosity, and perspective", "over-promising or ideological rigidity"),
    "Venus": ("warmth, diplomacy, and aesthetic ease", "avoiding hard truths or comfort-seeking"),
    "Saturn": ("stability, accountability, and endurance", "heaviness, criticism, or emotional restraint"),
    "Rahu": ("ambition, novelty, and strong curiosity", "restlessness, idealization, or boundary drift"),
    "Ketu": ("intuition, detachment, and depth", "withdrawal, distance, or sudden disinterest"),
}


def _overlay_copy(planet: str, house: int, src: str, tgt: str, depth: str, mode: str) -> Tuple[str, str]:
    """Return (polarity, text) tailored specifically to (planet, house) — zero generic house-only boilerplate."""
    pos_trait, neg_trait = PLANET_TRAIT[planet]
    dom = HOUSE_DOMAIN[house]
    if mode == "business" and house == 5:
        dom = "product strategy, creative bets, and risk judgment"
    elif mode == "business" and house == 7:
        dom = "co-founder agreements, client commitments, and equity trust"

    # Determine real Vedic polarity of planet in house
    if planet in ("Jupiter", "Venus"):
        polarity = "Supportive" if house not in (6, 8, 12) else "Mixed"
    elif planet in ("Mercury", "Moon"):
        polarity = "Supportive" if house in (1, 2, 3, 4, 5, 7, 9, 10, 11) else "Mixed"
    elif planet in ("Mars", "Saturn"):
        polarity = "Mixed" if house in (3, 6, 10, 11) else "Challenging"
    elif planet == "Sun":
        polarity = "Supportive" if house in (1, 9, 10, 11) else "Mixed"
    else:  # Rahu / Ketu
        polarity = "Mixed" if house in (3, 6, 10, 11) else "Challenging"

    # Craft sharp, planet-specific interpretations (never duplicate Sun vs Mercury or Saturn vs Venus!)
    special: Dict[Tuple[str, int], str] = {
        ("Sun", 9): f"{src}'s Sun illuminates {tgt}'s principles and long-range goals — energizing shared vision, though differing convictions can spark pride debates.",
        ("Mercury", 9): f"{src}'s Mercury stimulates {tgt}'s learning and worldview — making philosophical discussion lively, though debate can outweigh action if unchecked.",
        ("Saturn", 3): f"{src}'s Saturn brings disciplined focus to {tgt}'s everyday communication and planning — steady follow-through, but tone may feel overly cautious or blunt.",
        ("Mars", 12): f"{src}'s Mars activates {tgt}'s private recharge space — unspoken frustrations or sleep/schedule friction surface easily unless aired openly.",
        ("Ketu", 7): f"{src}'s Ketu on {tgt}'s partnership axis creates karmic intrigue paired with periodic detachment — explicit emotional reassurance protects against sudden distance.",
        ("Rahu", 7): f"{src}'s Rahu strongly magnetizes {tgt}'s partnership house — high initial draw paired with projection or shifting expectations that need clear boundaries.",
        ("Rahu", 1): f"{src}'s Rahu amplifies {tgt}'s personal ambition and visibility — exciting momentum, tempered by restlessness or over-idealizing each other.",
        ("Ketu", 1): f"{src}'s Ketu deepens {tgt}'s inner reflection — strong intuitive familiarity, though {tgt} may occasionally feel unseen or misunderstood.",
        ("Saturn", 7): f"{src}'s Saturn anchors {tgt}'s partnership house with serious commitment — durable loyalty if expectations are clear, heavy if criticism creeps in.",
        ("Jupiter", 7): f"{src}'s Jupiter expands goodwill and fairness in {tgt}'s partnership house — mutual respect and generous conflict recovery.",
        ("Venus", 7): f"{src}'s Venus brings diplomacy, grace, and genuine affection into {tgt}'s partnership house — a classic indicator of mutual consideration.",
        ("Mars", 7): f"{src}'s Mars brings candor and strong energy to {tgt}'s partnership house — decisive drive alongside risk of quick arguments if unchecked.",
        ("Moon", 4): f"{src}'s Moon brings emotional warmth to {tgt}'s home foundation — intuitive comfort and care, though moods resonate strongly.",
        ("Saturn", 4): f"{src}'s Saturn steadies {tgt}'s domestic foundations with structure — practical security that needs deliberate emotional warmth to avoid feeling austere.",
    }
    if (planet, house) in special:
        base_txt = special[(planet, house)]
    elif polarity == "Supportive":
        base_txt = f"{src}'s {planet} brings {pos_trait} directly into {tgt}'s {dom}."
    elif polarity == "Mixed":
        base_txt = f"{src}'s {planet} energizes {tgt}'s {dom} through {pos_trait}; watch for {neg_trait}."
    else:
        base_txt = f"{src}'s {planet} tests {tgt}'s {dom} via {neg_trait}; disciplined structure turns this into {pos_trait}."

    if depth == "scholar":
        nature_tag = "benefic" if planet in BENEFICS else "malefic/karmic"
        base_txt += f" [{nature_tag.title()} {planet} activating {tgt}'s Bhava {house}]"
    return polarity, base_txt


def _build_overlay_list(src_ch: Dict[str, Any], tgt_ch: Dict[str, Any], src: str, tgt: str, depth: str, mode: str) -> List[Dict[str, Any]]:
    if not tgt_ch.get("houses") or not tgt_ch.get("meta", {}).get("birth_time_known", True):
        return []
    asc_s = tgt_ch["houses"]["ascendant"]["sign_id"]
    out: List[Dict[str, Any]] = []
    for p in ALL_PLANETS:
        pd = src_ch["planets"][p]
        h_tgt = ((pd["sign_id"] - asc_s) % 12) + 1
        pol, txt = _overlay_copy(p, h_tgt, src, tgt, depth, mode)
        out.append({
            "planet": p,
            "sign": pd["sign"],
            "degree": round(pd["degree"], 2),
            "house": h_tgt,
            "polarity": pol,
            "theme": HOUSE_SIGNIFICATIONS[h_tgt - 1]["theme"],
            "meaning": txt,
        })
    return out


def _pair_aspect_copy(pa: str, pb: str, kind: str, nature: str) -> str:
    """Unique (planet pair, polarity) copy — never outputs harmonious prose for squares/oppositions."""
    key = tuple(sorted([pa, pb]))
    is_hard = nature == "tension"
    table: Dict[Tuple[str, str], Tuple[str, str]] = {
        ("Sun", "Sun"): ("Shared confidence and aligned goals; easy to champion each other.", "Competing leadership styles — decide ownership clearly so pride does not stall decisions."),
        ("Moon", "Sun"): ("Classic warmth: identity and emotional instinct reinforce each other.", "Head vs. heart pull — pause to validate feelings before offering logical fixes."),
        ("Mars", "Sun"): ("Strong shared momentum, courage, and decisive action.", "Sharp clashes of will; channel energy into clear goals rather than debating tone."),
        ("Mercury", "Sun"): ("Crisp intellectual rapport and mutual encouragement of ideas.", "Differences over framing or detail — agree on facts before judging intent."),
        ("Jupiter", "Sun"): ("Generous encouragement, optimism, and shared growth.", "Over-confidence or philosophical rigidity; stay grounded in concrete plans."),
        ("Sun", "Venus"): ("Natural warmth, appreciation, and graceful mutual support.", "Diverging tastes or affection styles; state preferences plainly without resentment."),
        ("Saturn", "Sun"): ("Durable mentoring dynamic and steady respect for structure.", "Authority/criticism friction — one partner may feel stifled or overly evaluated."),
        ("Moon", "Moon"): ("Deep emotional familiarity and natural shared rhythm.", "Contrasting emotional recovery speeds; respect space vs. closeness needs."),
        ("Mars", "Moon"): ("Protective energy and lively candid responsiveness.", "Quick emotional reactivity — blunt words can land harder than intended."),
        ("Mercury", "Moon"): ("Easy sharing of feelings and attentive everyday conversation.", "Logic vs. emotion mismatch; check whether the moment calls for empathy or problem-solving."),
        ("Jupiter", "Moon"): ("Emotional generosity, forgiveness, and protective goodwill.", "Unrealistic expectations or avoiding practical limits when moods soar."),
        ("Moon", "Venus"): ("Tender emotional rapport, kindness, and soothing harmony.", "Sensitivity to perceived neglect or differing comfort expectations; keep small rituals steady."),
        ("Moon", "Saturn"): ("Quiet loyalty and reliable emotional containment.", "Emotional chill or perceived criticism — prioritize explicit warmth and reassurance."),
        ("Mars", "Mars"): ("Matched energy levels and shared appetite for action.", "Escalating temper or competing turf; establish a cool-down rule early."),
        ("Mars", "Mercury"): ("Sharp strategic banter and fast problem-solving.", "Impatient debates or interrupting — slow down during tense talks."),
        ("Jupiter", "Mars"): ("Productive courage guided by sound ethics and vision.", "Over-ambition or risk mismatch; double-check downside before committing."),
        ("Mars", "Venus"): ("Vibrant spark, mutual pull, and lively creative chemistry.", "Mismatched timing or pursuit intensity — balance directness with tenderness."),
        ("Mars", "Saturn"): ("Disciplined execution when roles are defined carefully.", "Stop-go frustration: drive meets caution; respect both speed and safety."),
        ("Mercury", "Mercury"): ("Effortless conversation, humor, and compatible thinking pace.", "Over-talking past each other — summarize key decisions in writing."),
        ("Jupiter", "Mercury"): ("Inspiring big-picture thinking paired with practical clarity.", "Expectation gap: details vs. vision clash — confirm concrete commitments."),
        ("Mercury", "Venus"): ("Diplomatic, affectionate dialogue and shared aesthetic appreciation.", "Avoiding candid feedback to keep peace — name small concerns early."),
        ("Mercury", "Saturn"): ("Structured reasoning, careful planning, and reliable follow-through.", "Communication can feel overly critical or dry — balance rigor with encouragement."),
        ("Jupiter", "Jupiter"): ("Shared worldview, optimism, and compatible ethical compass.", "Competing beliefs or over-expansion without practical guardrails."),
        ("Jupiter", "Venus"): ("Warm generosity, mutual goodwill, and enjoyable shared life.", "Indulgence or glossing over practical trade-offs; maintain grounded budgets."),
        ("Jupiter", "Saturn"): ("Balanced blend of long-term vision and realistic execution.", "Push-pull between expansion and caution — turn debate into staged milestones."),
        ("Saturn", "Venus"): ("Enduring loyalty, steady devotion, and reliable commitment.", "Duty can overshadow warmth — protect dedicated time for ease and appreciation."),
        ("Saturn", "Saturn"): ("Shared respect for durability, responsibility, and patience.", "Double caution can feel rigid — intentionally schedule flexibility and rest."),
    }
    if key in table:
        pos, neg = table[key]
        return neg if is_hard else pos
    if is_hard:
        return f"Direct tension between {pa} and {pb} ({kind}) creates contrasting priorities requiring clear boundaries."
    return f"Constructive alignment between {pa} and {pb} ({kind}) supports natural collaboration."


def _compute_degree_aspects(chart_a: Dict[str, Any], chart_b: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], int, int]:
    aspects: List[Dict[str, Any]] = []
    harm, tens = 0, 0
    for pa in FOCUS_PLANETS:
        la = chart_a["planets"][pa]["longitude"]
        for pb in FOCUS_PLANETS:
            lb = chart_b["planets"][pb]["longitude"]
            sep = angular_dist(la, lb)
            if sep <= 7.0:
                kind = "Conjunction"
                nature = "tension" if ({pa, pb} <= {"Mars", "Saturn"}) or ({"Sun", "Saturn"} == {pa, pb}) or ({"Moon", "Saturn"} == {pa, pb}) or ({"Mars", "Moon"} == {pa, pb}) else "harmony"
                orb = sep
            elif abs(sep - 120.0) <= 7.0:
                kind, nature, orb = "Trine (120°)", "harmony", abs(sep - 120.0)
            elif abs(sep - 60.0) <= 6.0:
                kind, nature, orb = "Sextile (60°)", "harmony", abs(sep - 60.0)
            elif abs(sep - 90.0) <= 6.0:
                kind, nature, orb = "Square (90°)", "tension", abs(sep - 90.0)
            elif abs(sep - 180.0) <= 7.0:
                kind, nature, orb = "Opposition (180°)", "tension", abs(sep - 180.0)
            else:
                continue
            if nature == "harmony":
                harm += 1
            else:
                tens += 1
            aspects.append({
                "planet_a": pa, "lon_a": round(la, 2),
                "planet_b": pb, "lon_b": round(lb, 2),
                "aspect": kind,
                "orb": round(orb, 2),
                "orb_str": f"{orb:.2f}°",
                "nature": nature,
                "system": "degree",
                "meaning": _pair_aspect_copy(pa, pb, kind, nature),
            })
    aspects.sort(key=lambda x: x["orb"])
    return aspects, harm, tens


def _vedic_aspect_offsets(planet: str) -> List[int]:
    if planet == "Mars":
        return [4, 7, 8]
    if planet == "Jupiter":
        return [5, 7, 9]
    if planet == "Saturn":
        return [3, 7, 10]
    return [7]


def _ordinal(n: int) -> str:
    if 10 <= n % 100 <= 20:
        return f"{n}th"
    return f"{n}{({1: 'st', 2: 'nd', 3: 'rd'}).get(n % 10, 'th')}"


def _compute_vedic_drishti_links(chart_a: Dict[str, Any], chart_b: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Sign-based classical Vedic Graha Drishti (conjunction + 7th + Mars 4/8, Jupiter 5/9, Saturn 3/10)."""
    out: List[Dict[str, Any]] = []
    for pa in FOCUS_PLANETS:
        sa = chart_a["planets"][pa]["sign_id"]
        for pb in FOCUS_PLANETS:
            sb = chart_b["planets"][pb]["sign_id"]
            dist_ab = ((sb - sa) % 12) + 1
            dist_ba = ((sa - sb) % 12) + 1
            hit_label = None
            if sa == sb:
                hit_label = "Same Sign (Yuti)"
            elif dist_ab in _vedic_aspect_offsets(pa):
                hit_label = f"A→B {_ordinal(dist_ab)} Drishti"
            elif dist_ba in _vedic_aspect_offsets(pb):
                hit_label = f"B→A {_ordinal(dist_ba)} Drishti"
            if not hit_label:
                continue
            orb = angular_dist(chart_a["planets"][pa]["longitude"], chart_b["planets"][pb]["longitude"])
            nature = "harmony" if (pa in BENEFICS or pb in BENEFICS) and not (pa in ("Saturn", "Mars") and pb in ("Moon", "Sun") and sa == sb) else "tension"
            out.append({
                "planet_a": pa, "lon_a": round(chart_a["planets"][pa]["longitude"], 2),
                "planet_b": pb, "lon_b": round(chart_b["planets"][pb]["longitude"], 2),
                "aspect": hit_label,
                "orb": round(orb, 2),
                "orb_str": f"{orb:.2f}°",
                "nature": nature,
                "system": "vedic_drishti",
                "meaning": _pair_aspect_copy(pa, pb, hit_label, nature),
            })
    out.sort(key=lambda x: (0 if "Yuti" in x["aspect"] else 1, x["orb"]))
    return out[:28]


def _detect_interchart_yogas(
    chart_a: Dict[str, Any],
    chart_b: Dict[str, Any],
    label_a: str,
    label_b: str,
    degree_aspects: List[Dict[str, Any]],
    koota_map: Dict[str, float],
    mode: str,
) -> List[Dict[str, Any]]:
    """Detect deterministic cross-chart Vedic yogas & pressure patterns."""
    yogas: List[Dict[str, Any]] = []
    pa, pb = chart_a["planets"], chart_b["planets"]
    has_ha = bool(chart_a.get("houses") and chart_a.get("meta", {}).get("birth_time_known", True))
    has_hb = bool(chart_b.get("houses") and chart_b.get("meta", {}).get("birth_time_known", True))

    def _add(name: str, polarity: str, trigger: str, impact: str, mitigation: str = "") -> None:
        yogas.append({"name": name, "polarity": polarity, "trigger": trigger, "impact": impact, "mitigation": mitigation})

    def _house_in(p_lon_sign: int, target_ch: Dict[str, Any], has_h: bool) -> Optional[int]:
        if not has_h:
            return None
        return ((p_lon_sign - target_ch["houses"]["ascendant"]["sign_id"]) % 12) + 1

    # 1. Cross-Chart Gajakesari (one's Jupiter in Kendra 1/4/7/10 from other's Moon)
    for src_lbl, src_p, tgt_lbl, tgt_p in ((label_a, pa, label_b, pb), (label_b, pb, label_a, pa)):
        diff = ((src_p["Jupiter"]["sign_id"] - tgt_p["Moon"]["sign_id"]) % 12) + 1
        if diff in (1, 4, 7, 10):
            _add(
                "Cross-Chart Gajakesari Yoga",
                "Positive",
                f"{src_lbl}'s Jupiter ({src_p['Jupiter']['sign']}) in H{diff} from {tgt_lbl}'s Moon ({tgt_p['Moon']['sign']})",
                "Supports emotional maturity, wise counsel, and calm perspective during stressful seasons.",
            )

    # 2. Bhagyodaya / Dharma Activation (Jupiter or Sun in partner's 9th house)
    for src_lbl, src_p, tgt_lbl, tgt_ch, has_h in ((label_a, pa, label_b, chart_b, has_hb), (label_b, pb, label_a, chart_a, has_ha)):
        for lum in ("Jupiter", "Sun"):
            h = _house_in(src_p[lum]["sign_id"], tgt_ch, has_h)
            if h == 9:
                _add(
                    "Bhagyodaya / Dharma Activation",
                    "Positive",
                    f"{src_lbl}'s {lum} ({src_p[lum]['sign']}) activates {tgt_lbl}'s House 9",
                    "Encourages broadened horizons, mentorship, shared growth, and opportune timing together.",
                )

    # 3. Dhana & Labha Synergy (Jupiter/Venus activating partner's H2/H5/H11, or harmonious Venus-Jupiter)
    dhana_hits = []
    for src_lbl, src_p, tgt_lbl, tgt_ch, has_h in ((label_a, pa, label_b, chart_b, has_hb), (label_b, pb, label_a, chart_a, has_ha)):
        for ben in ("Jupiter", "Venus"):
            h = _house_in(src_p[ben]["sign_id"], tgt_ch, has_h)
            if h in (2, 11):
                dhana_hits.append(f"{src_lbl}'s {ben} in {tgt_lbl}'s H{h}")
    vj_harm = [a for a in degree_aspects if {a["planet_a"], a["planet_b"]} == {"Venus", "Jupiter"} and a["nature"] == "harmony"]
    if dhana_hits or vj_harm:
        trig = "; ".join(dhana_hits[:2] + ([f"Venus–Jupiter {vj_harm[0]['aspect']} ({vj_harm[0]['orb_str']})"] if vj_harm else []))
        _add(
            "Dhana & Labha Synergy",
            "Positive",
            trig,
            "Encourages resourcefulness, financial stability, and mutually reinforcing prosperity habits.",
        )

    # 4. Intellectual & Decision Catalyst (harmonious Mercury–Jupiter or Sun–Mercury)
    intel_hits = [a for a in degree_aspects if {a["planet_a"], a["planet_b"]} in ({"Mercury", "Jupiter"}, {"Sun", "Mercury"}) and a["nature"] == "harmony"]
    if intel_hits:
        top = intel_hits[0]
        _add(
            "Intellectual & Decision Catalyst",
            "Positive",
            f"{label_a}'s {top['planet_a']} {top['aspect']} {label_b}'s {top['planet_b']} ({top['orb_str']})",
            "Enhances structured problem-solving, shared strategic clarity, and constructive planning.",
        )

    # 5. Structural Anchor (Saturn trine/sextile Moon, Sun, or Venus)
    sat_harm = [a for a in degree_aspects if "Saturn" in {a["planet_a"], a["planet_b"]} and ({a["planet_a"], a["planet_b"]} & {"Moon", "Sun", "Venus"}) and a["aspect"] in ("Trine (120°)", "Sextile (60°)")]
    if sat_harm:
        top = sat_harm[0]
        _add(
            "Structural Anchor",
            "Positive",
            f"{label_a}'s {top['planet_a']} {top['aspect']} {label_b}'s {top['planet_b']} ({top['orb_str']})",
            "Promotes dependability, steady commitment, and durable long-term follow-through.",
        )

    # 6. Pressure: Authority & Ego Friction (Sun–Saturn or Mars–Sun hard aspects)
    auth_hard = [a for a in degree_aspects if {a["planet_a"], a["planet_b"]} in ({"Sun", "Saturn"}, {"Sun", "Mars"}) and a["nature"] == "tension"]
    if auth_hard:
        top = auth_hard[0]
        _add(
            "Authority & Ego Friction",
            "Challenging",
            f"{label_a}'s {top['planet_a']} {top['aspect']} {label_b}'s {top['planet_b']} ({top['orb_str']})",
            "Creates risk of control struggles, blunt criticism, or mismatched decision speed.",
            "Define clear decision ownership in advance and separate critique of ideas from critique of character.",
        )

    # 7. Pressure: Emotional Turbulence / Illusion (Moon–Rahu/Ketu same/opp or tight Moon–Saturn friction)
    for src_lbl, src_p, tgt_lbl, tgt_p in ((label_a, pa, label_b, pb), (label_b, pb, label_a, pa)):
        for node in ("Rahu", "Ketu"):
            sep = angular_dist(src_p[node]["longitude"], tgt_p["Moon"]["longitude"])
            if sep <= 9.0 or abs(sep - 180.0) <= 9.0:
                kind = "conjunct" if sep <= 9.0 else "opposite"
                _add(
                    f"Emotional Turbulence ({node}–Moon)",
                    "Challenging",
                    f"{src_lbl}'s {node} {kind} {tgt_lbl}'s Moon ({min(sep, abs(sep - 180.0)):.2f}°)",
                    "Heightens sensitivity, projected assumptions, or sudden emotional distance under stress.",
                    "Slow down during ambiguity; verify intentions directly rather than reacting to silence.",
                )
    ms_hard = [a for a in degree_aspects if {a["planet_a"], a["planet_b"]} == {"Moon", "Saturn"} and a["nature"] == "tension"]
    if ms_hard:
        top = ms_hard[0]
        _add(
            "Emotional Restraint Pattern (Moon–Saturn)",
            "Challenging",
            f"{label_a}'s {top['planet_a']} {top['aspect']} {label_b}'s {top['planet_b']} ({top['orb_str']})",
            "One partner may feel cautious, judged, or under-acknowledged when workloads rise.",
            "Build explicit appreciation rituals and avoid problem-solving coldly when empathy is needed.",
        )

    # 8. Pressure: Communication & Expectation Gap (Mercury–Jupiter/Mars hard or low Graha Maitri)
    comm_hard = [a for a in degree_aspects if {a["planet_a"], a["planet_b"]} in ({"Mercury", "Jupiter"}, {"Mercury", "Mars"}) and a["nature"] == "tension"]
    if comm_hard or (mode == "romance" and koota_map.get("Graha Maitri", 5) <= 1.0):
        trigs = []
        if comm_hard:
            t = comm_hard[0]
            trigs.append(f"{t['planet_a']} {t['aspect']} {t['planet_b']} ({t['orb_str']})")
        if koota_map.get("Graha Maitri", 5) <= 1.0:
            trigs.append(f"Graha Maitri {koota_map['Graha Maitri']}/5")
        _add(
            "Communication & Expectation Gap",
            "Mixed" if not comm_hard else "Challenging",
            " · ".join(trigs),
            "Risk of talking past each other or interpreting differing tones as disagreement.",
            "Summarize decisions in plain words before closing high-stakes conversations.",
        )

    # 9. Mixed/Challenging: Karmic Push-Pull (Rahu/Ketu overlaying partner's 1st/7th house)
    karmic_hits = []
    for src_lbl, src_p, tgt_lbl, tgt_ch, has_h in ((label_a, pa, label_b, chart_b, has_hb), (label_b, pb, label_a, chart_a, has_ha)):
        for node in ("Rahu", "Ketu"):
            h = _house_in(src_p[node]["sign_id"], tgt_ch, has_h)
            if h in (1, 7):
                karmic_hits.append(f"{src_lbl}'s {node} in {tgt_lbl}'s H{h}")
    if karmic_hits:
        _add(
            "Karmic Push-Pull (Nodal Axis)",
            "Mixed",
            "; ".join(karmic_hits[:3]),
            "Strong magnetism and rapid familiarity paired with periodic restlessness or boundary testing.",
            "Maintain independent interests and clear mutual expectations to keep growth healthy.",
        )

    return yogas


def _mutual_impact_matrix(
    chart_a: Dict[str, Any],
    chart_b: Dict[str, Any],
    label_a: str,
    label_b: str,
    overlays_b_in_a: List[Dict[str, Any]],
    overlays_a_in_b: List[Dict[str, Any]],
    degree_aspects: List[Dict[str, Any]],
    koota_map: Dict[str, float],
    d9_check: Dict[str, Any],
    papa_diff: float,
    mode: str,
) -> List[Dict[str, Any]]:
    """Structured 6-domain mutual impact matrix comparing A→B, B→A, Positive & Watch-Out."""
    def _pick_ov(ov_list: List[Dict[str, Any]], houses: set[int]) -> Optional[Dict[str, Any]]:
        for o in ov_list:
            if o["house"] in houses:
                return o
        return None

    def _status(pos_c: int, neg_c: int) -> str:
        if pos_c >= neg_c + 2:
            return "Strong Tailwind"
        if pos_c >= neg_c:
            return "Balanced with Trade-offs"
        return "Requires Active Management"

    def _dom_row(did: str, title: str, target_pls: set[str], target_hs: set[int], extra_pos: str, extra_neg: str) -> Dict[str, Any]:
        ov_ab = _pick_ov(overlays_a_in_b, target_hs)
        ov_ba = _pick_ov(overlays_b_in_a, target_hs)
        harm_l = [a for a in degree_aspects if ({a["planet_a"], a["planet_b"]} & target_pls) and a["nature"] == "harmony"]
        tens_l = [a for a in degree_aspects if ({a["planet_a"], a["planet_b"]} & target_pls) and a["nature"] == "tension"]
        return {
            "id": did,
            "domain": title,
            "net_dynamic": _status(len(harm_l), len(tens_l)),
            "a_to_b": ov_ab["meaning"] if ov_ab else f"{label_a}'s planetary emphasis links indirectly via cross-aspects ({len(harm_l)} supportive / {len(tens_l)} tense).",
            "b_to_a": ov_ba["meaning"] if ov_ba else f"{label_b}'s planetary emphasis links indirectly via cross-aspects ({len(harm_l)} supportive / {len(tens_l)} tense).",
            "positive": (f"{harm_l[0]['planet_a']}–{harm_l[0]['planet_b']} {harm_l[0]['aspect']} ({harm_l[0]['orb_str']}): {harm_l[0]['meaning']}" if harm_l else extra_pos),
            "watch_out": (f"{tens_l[0]['planet_a']}–{tens_l[0]['planet_b']} {tens_l[0]['aspect']} ({tens_l[0]['orb_str']}): {tens_l[0]['meaning']}" if tens_l else extra_neg),
        }

    comm_title = "Commitment, Domestic Harmony & Trust" if mode == "romance" else ("Governance, Equity & Role Clarity" if mode == "business" else "Reliability, Boundaries & Trust")
    return [
        _dom_row("career", "Career, Ambition & Public Growth", {"Sun", "Saturn", "Mars"}, {10, 6},
                 "No tight career-axis friction detected; mutual pride strengthens when goals stay transparent.",
                 "Watch pacing mismatch between speed and caution in shared initiatives."),
        _dom_row("wealth", "Wealth, Stability & Resource Building", {"Jupiter", "Venus"}, {2, 11},
                 "Constructive baseline for steady financial habits and long-term resource stewardship.",
                 "Align budgets and spending risk tolerance early to prevent quiet friction."),
        _dom_row("emotional", "Emotional Security & Mental Peace", {"Moon"}, {4},
                 f"Supportive Bhakoot ({koota_map.get('Bhakoot', 0)}/7) & Gana ({koota_map.get('Gana', 0)}/6) assist emotional grounding.",
                 "Differing recovery speeds under stress; communicate reassurance needs directly."),
        _dom_row("communication", "Communication, Intellect & Decisions", {"Mercury"}, {3, 9},
                 f"Graha Maitri ({koota_map.get('Graha Maitri', 0)}/5) reinforces conversational alignment.",
                 "Paraphrase key commitments during disagreements to prevent misread tone."),
        _dom_row("commitment", comm_title, {"Venus", "Saturn"}, {7, 4},
                 ("D9 Venus/Mars alignment supports long-term partnership depth." if d9_check.get("venus_mars_harmony") else "Complementary D9 values encourage intentional shared rituals."),
                 "Put expectations and boundary rules in writing or explicit spoken agreements."),
        _dom_row("longterm", "Long-Term Resilience & Karmic Direction", {"Saturn", "Jupiter"}, {8, 9, 12},
                 (f"Balanced Papa Samyam intensity (diff {papa_diff}) aids long-range resilience." if papa_diff <= 1.5 else "Complementary strengths help weather long-term transitions."),
                 "Review Dasha transition windows so neither partner feels blindsided by changing bandwidth."),
    ]


def _five_year_dasha_sync(chart_a: Dict[str, Any], chart_b: Dict[str, Any], label_a: str, label_b: str) -> Dict[str, Any]:
    """Dual-track 5-year Vimshottari timeline sampled every 6 months with Sade Sati overlap."""
    va = ((chart_a.get("dashas") or {}).get("vimshottari") or {}).get("mahadashas")
    vb = ((chart_b.get("dashas") or {}).get("vimshottari") or {}).get("mahadashas")
    if not va or not vb:
        return {"available": False}

    def _find(mds: List[Dict[str, Any]], iso: str) -> Optional[Dict[str, str]]:
        for md in mds:
            if md["start"] <= iso < md["end"]:
                for ad in md.get("antardashas") or []:
                    if ad["start"] <= iso < ad["end"]:
                        return {"md": md["lord"], "ad": ad["lord"], "ad_end": ad["end"]}
                return {"md": md["lord"], "ad": md["lord"], "ad_end": md["end"]}
        return None

    def _season(lord: str) -> str:
        if lord in {"Jupiter", "Venus", "Moon", "Mercury"}:
            return "Expansion"
        if lord in {"Saturn", "Sun", "Mars"}:
            return "Building"
        return "Transition"

    def _sade_sati_phase(sat_sign: int, moon_sign: int) -> Optional[str]:
        diff = ((sat_sign - moon_sign) % 12) + 1
        if diff == 12:
            return "Sade Sati (Rising)"
        if diff == 1:
            return "Sade Sati (Peak)"
        if diff == 2:
            return "Sade Sati (Setting)"
        if diff == 4:
            return "Dhaiya (H4)"
        if diff == 8:
            return "Dhaiya (H8)"
        return None

    from .ephemeris import calc_all_planets, utc_to_jd

    moon_a_s = chart_a["planets"]["Moon"]["sign_id"]
    moon_b_s = chart_b["planets"]["Moon"]["sign_id"]
    ayan_a = chart_a.get("meta", {}).get("ayanamsa", "lahiri")

    start = datetime.now(timezone.utc)
    bands: List[Dict[str, Any]] = []
    for step in range(10):  # 5 years in 6-month steps
        dt = start + timedelta(days=int(step * 182.62))
        iso = dt.strftime("%Y-%m-%d")
        fa = _find(va, iso)
        fb = _find(vb, iso)
        if not fa or not fb:
            continue
        sa, sb = _season(fa["ad"]), _season(fb["ad"])
        ss_a: Optional[str] = None
        ss_b: Optional[str] = None
        try:
            sat_s = calc_all_planets(utc_to_jd(dt), ayanamsa=ayan_a)["Saturn"]["sign_id"]
            ss_a = _sade_sati_phase(sat_s, moon_a_s)
            ss_b = _sade_sati_phase(sat_s, moon_b_s)
        except Exception:
            pass
        if sa == "Expansion" and sb == "Expansion":
            tag = "Aligned Expansion"
        elif sa == "Transition" and sb == "Transition":
            tag = "Joint Transition"
        elif sa == "Transition" or sb == "Transition":
            tag = "Asymmetric Transition"
        elif sa == sb:
            tag = "Aligned Building"
        else:
            tag = "Mixed Tempo"
        bands.append({
            "date_iso": iso,
            "label": dt.strftime("%b %Y"),
            "a_period": f"{fa['md']}–{fa['ad']}",
            "a_season": sa,
            "b_period": f"{fb['md']}–{fb['ad']}",
            "b_season": sb,
            "sync_tag": tag,
            "sade_sati_a": ss_a,
            "sade_sati_b": ss_b,
            "sade_sati_overlap": bool(ss_a and ss_b),
        })

    cur_a = _find(va, start.strftime("%Y-%m-%d"))
    cur_b = _find(vb, start.strftime("%Y-%m-%d"))
    sa0 = _season(cur_a["ad"]) if cur_a else "—"
    sb0 = _season(cur_b["ad"]) if cur_b else "—"
    return {
        "available": True,
        "a": {**(cur_a or {}), "season": sa0},
        "b": {**(cur_b or {}), "season": sb0},
        "sync_note": (
            f"Both {label_a} and {label_b} are currently in {sa0} phases — priorities align more smoothly."
            if sa0 == sb0
            else f"{label_a} is in a {sa0} phase while {label_b} is in a {sb0} phase — budget intentionally for differing bandwidth."
        ),
        "timeline_5y": bands,
    }


def _jaimini_and_d9_deep(chart_a: Dict[str, Any], chart_b: Dict[str, Any], label_a: str, label_b: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    has_both = bool(chart_a.get("vargas") and chart_b.get("vargas") and chart_a.get("houses") and chart_b.get("houses"))
    if not has_both:
        return {"available": False}, {"available": False}

    da = chart_a["vargas"]["vargas"]["D9"]["placements"]
    db = chart_b["vargas"]["vargas"]["D9"]["placements"]
    elem_match = lambda p1, p2: SIGNS[da[p1]["sign_id"]]["element"] == SIGNS[db[p2]["sign_id"]]["element"]
    l7_a = SIGN_LORDS[(chart_a["houses"]["ascendant"]["sign_id"] + 6) % 12]
    l7_b = SIGN_LORDS[(chart_b["houses"]["ascendant"]["sign_id"] + 6) % 12]

    def _d9_dignity(p: str, s_id: int) -> str:
        from .constants import DEBILITATION, EXALTATION, PLANET_OWNED_SIGNS
        if s_id == EXALTATION[p][0]:
            return "Exalted"
        if s_id == DEBILITATION[p][0]:
            return "Debilitated"
        if s_id in PLANET_OWNED_SIGNS[p]:
            return "Own Sign"
        return "Standard"

    d9_check = {
        "available": True,
        "venus_a": da["Venus"]["sign"],
        "venus_a_dignity": _d9_dignity("Venus", da["Venus"]["sign_id"]),
        "venus_b": db["Venus"]["sign"],
        "venus_b_dignity": _d9_dignity("Venus", db["Venus"]["sign_id"]),
        "jupiter_a": da["Jupiter"]["sign"],
        "jupiter_a_dignity": _d9_dignity("Jupiter", da["Jupiter"]["sign_id"]),
        "jupiter_b": db["Jupiter"]["sign"],
        "jupiter_b_dignity": _d9_dignity("Jupiter", db["Jupiter"]["sign_id"]),
        "venus_mars_harmony": elem_match("Venus", "Mars") or elem_match("Mars", "Venus") or elem_match("Venus", "Venus"),
        "jupiter_harmony": elem_match("Jupiter", "Jupiter") or ((da["Jupiter"]["sign_id"] - db["Jupiter"]["sign_id"]) % 12 in (0, 4, 6, 8)),
        "seventh_lords": f"{l7_a} ({da[l7_a]['sign']} in D9) × {l7_b} ({db[l7_b]['sign']} in D9)",
        "d9_asc_pair": f"{da['Ascendant']['sign']} × {db['Ascendant']['sign']}",
    }

    ja, jb = chart_a.get("jaimini"), chart_b.get("jaimini")
    if not (ja and jb):
        return d9_check, {"available": False}

    dk_a = next((k for k in ja["karakas_7"] if k["code"] == "DK"), None)
    dk_b = next((k for k in jb["karakas_7"] if k["code"] == "DK"), None)
    ul_a = next((p for p in ja["arudha_padas"] if p["code"] == "UL"), None)
    ul_b = next((p for p in jb["arudha_padas"] if p["code"] == "UL"), None)

    def _dk_synthesis(dk: Optional[Dict[str, Any]], src: str, tgt: str, tgt_ch: Dict[str, Any]) -> str:
        if not dk:
            return ""
        tgt_moon = tgt_ch["planets"]["Moon"]["sign"]
        tgt_asc = tgt_ch["houses"]["ascendant"]["sign"]
        tgt_ven = tgt_ch["planets"]["Venus"]["sign"]
        matches = []
        if dk["sign"] == tgt_moon:
            matches.append(f"{tgt}'s Moon sign ({tgt_moon})")
        if dk["sign"] == tgt_asc:
            matches.append(f"{tgt}'s Rising sign ({tgt_asc})")
        if dk["sign"] == tgt_ven:
            matches.append(f"{tgt}'s Venus sign ({tgt_ven})")
        if matches:
            return f"{src}'s Darakaraka {dk['planet']} ({dk['sign']}) directly echoes {' & '.join(matches)} — a strong classical resonance marker."
        h_in_tgt = ((tgt_ch["planets"][dk["planet"]]["sign_id"] - tgt_ch["houses"]["ascendant"]["sign_id"]) % 12) + 1
        return f"{src}'s Darakaraka {dk['planet']} ({dk['sign']}) reflects qualities tied to {PLANET_TRAIT[dk['planet']][0]}; {tgt}'s natal {dk['planet']} sits in House {h_in_tgt} ({tgt_ch['planets'][dk['planet']]['sign']}), shaping how those expectations meet reality."

    def _ul_2nd(ul: Optional[Dict[str, Any]], ch: Dict[str, Any]) -> Optional[Dict[str, str]]:
        if not ul:
            return None
        s2 = (ul["arudha_sign_id"] + 1) % 12
        lord2 = SIGN_LORDS[s2]
        occ = [p for p in ALL_PLANETS if ch["planets"][p]["sign_id"] == s2]
        return {"sign": SIGN_NAMES[s2], "lord": lord2, "occupants": ", ".join(occ) if occ else "None"}

    def _spouse_karaka_info(ch: Dict[str, Any], label: str) -> Dict[str, str]:
        g = (ch.get("meta") or {}).get("gender", "unspecified")
        d9_p = ch["vargas"]["vargas"]["D9"]["placements"]
        if g == "female":
            p = "Jupiter"
            trad = "Stri Jataka (secondary spouse karaka)"
        elif g == "male":
            p = "Venus"
            trad = "Purusha Jataka (secondary spouse karaka)"
        else:
            return {
                "gender": g,
                "planet": "Jupiter & Venus",
                "tradition": "Neutral dual-karaka lens",
                "summary": f"{label}: Both Venus ({d9_p['Venus']['sign']} in D9, {_d9_dignity('Venus', d9_p['Venus']['sign_id'])}) and Jupiter ({d9_p['Jupiter']['sign']} in D9, {_d9_dignity('Jupiter', d9_p['Jupiter']['sign_id'])}) are evaluated equally.",
            }
        dig_d9 = _d9_dignity(p, d9_p[p]["sign_id"])
        pd = ch["planets"][p]
        return {
            "gender": g,
            "planet": p,
            "tradition": trad,
            "summary": f"{label} ({g.title()} · {trad}): {p} in D1 {pd['sign']} (H{pd.get('house', '?')}) and D9 {d9_p[p]['sign']} ({dig_d9}).",
        }

    jaimini_mirror = {
        "available": True,
        "dk_a": dk_a,
        "dk_b": dk_b,
        "ul_a": ul_a["arudha_sign"] if ul_a else None,
        "ul_b": ul_b["arudha_sign"] if ul_b else None,
        "ul_a_2nd": _ul_2nd(ul_a, chart_a),
        "ul_b_2nd": _ul_2nd(ul_b, chart_b),
        "spouse_karaka_a": _spouse_karaka_info(chart_a, label_a),
        "spouse_karaka_b": _spouse_karaka_info(chart_b, label_b),
        "ul_axis_note": f"Upapada Lagna (UL): {ul_a['arudha_sign']} × {ul_b['arudha_sign']}" if ul_a and ul_b else "",
        "notes": [n for n in (_dk_synthesis(dk_a, label_a, label_b, chart_b), _dk_synthesis(dk_b, label_b, label_a, chart_a)) if n],
    }
    return d9_check, jaimini_mirror


def _tara_bala_cross_check(chart_a: Dict[str, Any], chart_b: Dict[str, Any]) -> Dict[str, Any]:
    na, nb = chart_a["planets"]["Moon"]["nakshatra_id"], chart_b["planets"]["Moon"]["nakshatra_id"]
    c_ab = ((nb - na) % 27) % 9 + 1
    c_ba = ((na - nb) % 27) % 9 + 1
    na_ab, de_ab = TARA_NAMES[c_ab]
    na_ba, de_ba = TARA_NAMES[c_ba]
    return {
        "a_to_b": {"count": c_ab, "name": na_ab, "tone": de_ab, "supportive": c_ab not in (3, 5, 7)},
        "b_to_a": {"count": c_ba, "name": na_ba, "tone": de_ba, "supportive": c_ba not in (3, 5, 7)},
    }


def _composite_midpoints(chart_a: Dict[str, Any], chart_b: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Shortest-arc sidereal midpoint for core relationship planets."""
    out: List[Dict[str, Any]] = []
    for p in ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn"]:
        la = chart_a["planets"][p]["longitude"]
        lb = chart_b["planets"][p]["longitude"]
        diff = ((lb - la + 180.0) % 360.0) - 180.0
        mid = (la + diff / 2.0) % 360.0
        s_id = int(mid // 30)
        deg = mid % 30
        out.append({"planet": p, "sign": SIGN_NAMES[s_id], "degree": f"{deg:.1f}°", "longitude": round(mid, 2)})
    return out


def _dynamic_conversations(
    degree_aspects: List[Dict[str, Any]],
    ashtakoota: List[Dict[str, Any]],
    mode: str,
) -> List[Dict[str, str]]:
    """Generate 5 chart-driven conversation prompts — ≥3 tied strictly to tightest friction / lowest Kootas."""
    prompts: List[Dict[str, str]] = []
    hard = [a for a in degree_aspects if a["nature"] == "tension"]
    for asp in hard[:3]:
        pair = {asp["planet_a"], asp["planet_b"]}
        src = f"{asp['planet_a']} {asp['aspect'].split()[0]} {asp['planet_b']} · {asp['orb_str']}"
        if "Mercury" in pair:
            q = "When discussions turn tense, how should we flag misheard intent before debating conclusions?"
        elif "Saturn" in pair:
            q = "Where does caution or responsibility start feeling like criticism, and how can we soften that tone?"
        elif "Mars" in pair:
            q = "What concrete pause or escalation rule helps us resolve blunt disagreements respectfully?"
        elif "Moon" in pair and "Venus" in pair:
            q = "What specific gestures make each of us feel reassured when emotional pacing diverges?"
        else:
            q = f"How do we honor both {asp['planet_a']} and {asp['planet_b']} priorities when time is tight?"
        prompts.append({"question": q, "source": src})

    weak_k = sorted(ashtakoota, key=lambda k: k["score"] / max(1, k["max"]))
    if mode == "romance":
        for k in weak_k[:2]:
            if len(prompts) >= 5:
                break
            prompts.append({
                "question": f"Regarding {k['koota']} ({k['score']}/{k['max']}): {k['action_tip']}",
                "source": f"{k['koota']} · {k['score']}/{k['max']}",
            })

    defaults = (
        [
            ("How will we divide final decision authority when speed vs. caution conflict?", "Co-Founder Governance"),
            ("What runway, equity vesting, and fair exit terms protect both sides upfront?", "Co-Founder Risk"),
            ("Which weekly check-in cadence surfaces friction before deadlines slip?", "Co-Founder Ops"),
        ]
        if mode == "business"
        else [
            ("When life gets busy, what low-pressure habit keeps trust and warmth intact?", "Friendship Rhythm"),
            ("How comfortably can we offer honest feedback without turning defensive?", "Friendship Trust"),
            ("What boundaries keep personal energy respected over long stretches?", "Friendship Boundaries"),
        ]
        if mode == "friendship"
        else [
            ("How do we balance shared savings security with spontaneous enjoyment?", "Shared Values"),
            ("Which family traditions or boundaries feel essential versus flexible?", "Domestic Alignment"),
        ]
    )
    for q, src in defaults:
        if len(prompts) >= 5:
            break
        if all(p["question"] != q for p in prompts):
            prompts.append({"question": q, "source": src})
    return prompts[:5]


def _planet_profile_card(ch: Dict[str, Any], label: str) -> Dict[str, Any]:
    meta = ch["meta"]
    known = bool(meta.get("birth_time_known") and ch.get("houses"))
    moon = ch["planets"]["Moon"]
    nak = NAKSHATRAS[moon["nakshatra_id"]]
    va = ((ch.get("dashas") or {}).get("vimshottari") or {}).get("active") or {}
    d9_pls = ch["vargas"]["vargas"]["D9"]["placements"] if known and ch.get("vargas") else {}
    rows = []
    if known and ch.get("houses"):
        a = ch["houses"]["ascendant"]
        rows.append({
            "planet": "Ascendant", "sign": a["sign"], "dms": a["dms"],
            "nakshatra": f"{a['nakshatra']} P{a['pada']}", "rx": False, "house": "H1",
            "d9_sign": d9_pls.get("Ascendant", {}).get("sign", "—"),
        })
    for p in ALL_PLANETS:
        pd = ch["planets"][p]
        rows.append({
            "planet": p, "sign": pd["sign"], "dms": pd["dms"],
            "nakshatra": f"{pd['nakshatra']} P{pd['pada']}", "rx": bool(pd.get("show_retro_badge")),
            "house": f"H{pd['house']}" if known and pd.get("house") else "—",
            "d9_sign": d9_pls.get(p, {}).get("sign", "—"),
        })
    return {
        "name": label,
        "gender": meta.get("gender", "unspecified"),
        "input_local": meta.get("input_local", "—"),
        "birth_time_known": known,
        "location": meta.get("location", "—"),
        "coords": f"{meta.get('lat', 0):.3f}, {meta.get('lon', 0):.3f}",
        "timezone": meta.get("timezone", "UTC"),
        "ayanamsa": f"{meta.get('ayanamsa', 'lahiri').title()} {meta.get('ayanamsa_dms', '')}",
        "lagna": f"{ch['houses']['ascendant']['sign']} {ch['houses']['ascendant']['dms']}" if known else "Time Unknown (Moon-only)",
        "lagna_sign_id": ch["houses"]["ascendant"]["sign_id"] if known else None,
        "moon": f"{moon['sign']} {moon['dms']}",
        "nakshatra": f"{moon['nakshatra']} P{moon['pada']}",
        "gana": nak["gana"],
        "nadi": nak["nadi"],
        "yoni": f"{nak['yoni']} ({'Male' if nak['yoni_gender'] == 'M' else 'Female'} Yoni)",
        "active_dasha": f"{va['mahadasha']}–{va['antardasha']}" if va else "Withheld",
        "d1_placements": {**ch["planets"], **({"Ascendant": ch["houses"]["ascendant"]} if known else {})},
        "d9_placements": d9_pls if known else {},
        "d9_asc_sign_id": ch["vargas"]["vargas"]["D9"]["asc_sign_id"] if known and ch.get("vargas") else None,
        "table": rows,
    }
