"""Transparent, source-cited classical Vedic Yogas & Doshas engine.

Every detected yoga explicitly lists:
- exact rule condition
- exact participating planets, houses, signs, and degrees
- status / cancellation checks (e.g. Neecha Bhanga, Kuja Dosha, Kemadruma)
- classical source attribution
"""

from __future__ import annotations

from typing import Any, Dict, List

from .constants import (
    DEBILITATION,
    EXALTATION,
    PLANET_OWNED_SIGNS,
    SEVEN_PLANETS,
    SIGN_LORDS,
    SIGN_NAMES,
)


def compute_yogas(
    planets: Dict[str, Dict[str, Any]],
    asc_sign_id: int,
    states: Dict[str, Dict[str, Any]],
    aspects: Dict[str, Any],
) -> Dict[str, Any]:
    """Evaluate classical Parashari Yogas & Doshas with transparent citations."""
    def h_from_lagna(p: str) -> int:
        return ((planets[p]["sign_id"] - asc_sign_id) % 12) + 1

    def h_from_moon(p: str) -> int:
        return ((planets[p]["sign_id"] - planets["Moon"]["sign_id"]) % 12) + 1

    def h_lord(h: int) -> str:
        return SIGN_LORDS[(asc_sign_id + h - 1) % 12]

    def same_sign(p1: str, p2: str) -> bool:
        return planets[p1]["sign_id"] == planets[p2]["sign_id"]

    def mutual_aspect_or_conj(p1: str, p2: str) -> bool:
        if p1 == p2:
            return False
        if same_sign(p1, p2):
            return True
        return (p2 in aspects["incoming"].get(p1, [])) and (p1 in aspects["incoming"].get(p2, []))

    yogas: List[Dict[str, Any]] = []
    doshas: List[Dict[str, Any]] = []

    def add_yoga(name: str, category: str, strength: str, involved: List[str], reason: str, effect: str, source: str):
        yogas.append({
            "name": name,
            "category": category,
            "strength": strength,
            "planets": involved,
            "reason": reason,
            "effect": effect,
            "source": source,
        })

    def add_dosha(name: str, severity: str, involved: List[str], reason: str, cancellations: List[str], source: str):
        doshas.append({
            "name": name,
            "severity": severity,
            "planets": involved,
            "reason": reason,
            "cancellations": cancellations,
            "is_cancelled": len(cancellations) > 0,
            "source": source,
        })

    # 1. Pancha Mahapurusha Yogas (Mars, Mercury, Jupiter, Venus, Saturn in Kendra in Own/Exalt sign)
    pm_map = {
        "Mars": ("Ruchaka Yoga", "Courage, leadership, physical vitality, executive mastery"),
        "Mercury": ("Bhadra Yoga", "Sharp intellect, eloquence, commerce, analytical skill"),
        "Jupiter": ("Hamsa Yoga", "Wisdom, integrity, spiritual grace, noble reputation"),
        "Venus": ("Malavya Yoga", "Aesthetics, comfort, harmonious relationships, creative grace"),
        "Saturn": ("Shasha Yoga", "Discipline, endurance, administrative authority, mass influence"),
    }
    for p, (y_name, eff) in pm_map.items():
        h = h_from_lagna(p)
        dig = states[p]["dignity"]
        if h in (1, 4, 7, 10) and dig in ("Exalted", "Moolatrikona", "Own Sign"):
            st = "Very Strong" if not states[p]["is_combust"] else "Weakened (Combust)"
            add_yoga(
                y_name, "Pancha Mahapurusha", st, [p],
                f"{p} in {planets[p]['sign']} (House {h}, Kendra) with dignity '{dig}'",
                eff, "BPHS Ch. 75 / Phaladeepika Ch. 6",
            )

    # 2. Gaja Kesari Yoga (Jupiter in Kendra from Moon)
    jup_from_moon = h_from_moon("Jupiter")
    if jup_from_moon in (1, 4, 7, 10):
        st = "Strong" if states["Jupiter"]["dignity"] not in ("Debilitated",) and not states["Jupiter"]["is_combust"] else "Moderate"
        add_yoga(
            "Gaja Kesari Yoga", "Benefic / Fame", st, ["Jupiter", "Moon"],
            f"Jupiter ({planets['Jupiter']['sign']}) is in House {jup_from_moon} (Kendra) from Moon ({planets['Moon']['sign']})",
            "Lasting reputation, wise judgment, emotional resilience, and respect",
            "BPHS Ch. 36 / Phaladeepika Ch. 6",
        )

    # 3. Budhaditya Yoga (Sun + Mercury conjunct)
    if same_sign("Sun", "Mercury"):
        st = "Strong" if not states["Mercury"]["is_combust"] else "Moderated (Mercury Combust)"
        add_yoga(
            "Budhaditya Yoga", "Intellect", st, ["Sun", "Mercury"],
            f"Sun and Mercury conjoin in {planets['Sun']['sign']} (House {h_from_lagna('Sun')}), separation {states['Mercury']['sun_separation_deg']}°",
            "Sharp analytical mind, articulation, scholarly & administrative competence",
            "BPHS Ch. 36",
        )

    # 4. Chandra-Mangala Yoga (Moon + Mars conjunct or 7th mutual aspect)
    if same_sign("Moon", "Mars") or h_from_moon("Mars") == 7:
        add_yoga(
            "Chandra-Mangala Yoga", "Dhana / Drive", "Moderate-Strong", ["Moon", "Mars"],
            f"Moon ({planets['Moon']['sign']}) and Mars ({planets['Mars']['sign']}) occupy {'same sign' if same_sign('Moon', 'Mars') else '1/7 axis'}",
            "Financial initiative, emotional drive, bold enterprise (temper impulsiveness)",
            "Saravali / Phaladeepika",
        )

    # 5. Kendra-Trikona Raja Yogas & Dharma-Karmadhipati Yoga
    kendra_lords = {h_lord(h) for h in (1, 4, 7, 10)}
    trikona_lords = {h_lord(h) for h in (1, 5, 9)}
    non_lagna_kendra = {h_lord(h) for h in (4, 7, 10)}
    non_lagna_trikona = {h_lord(h) for h in (5, 9)}
    yogakarakas = non_lagna_kendra & non_lagna_trikona
    for yk in sorted(yogakarakas):
        add_yoga(
            f"Yogakaraka ({yk})", "Raja Yoga", "Very Strong", [yk],
            f"{yk} simultaneously owns a Kendra (4/7/10) and a Trikona (5/9) house from {SIGN_NAMES[asc_sign_id]} Lagna",
            "Single-planet powerhouse conferring rise, authority, and fortune in its Dasha",
            "BPHS Ch. 34",
        )
    seen_pairs = set()
    for kl in sorted(kendra_lords):
        for tl in sorted(trikona_lords):
            if kl == tl:
                continue
            pair = tuple(sorted([kl, tl]))
            if pair in seen_pairs:
                continue
            if mutual_aspect_or_conj(kl, tl):
                seen_pairs.add(pair)
                is_dk = (kl in (h_lord(9), h_lord(10)) and tl in (h_lord(9), h_lord(10)))
                add_yoga(
                    "Dharma-Karmadhipati Yoga" if is_dk else "Raja Yoga",
                    "Raja Yoga", "Strong", list(pair),
                    f"Kendra lord {kl} (H{h_from_lagna(kl)}) and Trikona lord {tl} (H{h_from_lagna(tl)}) are {'conjunct' if same_sign(kl, tl) else 'in mutual aspect'}",
                    "Leadership, career prominence, aligned purpose and authority" if is_dk else "Elevation in status, fortune, and constructive achievements",
                    "BPHS Ch. 41",
                )

    # 6. Dhana Yogas (connection between 2nd & 11th, or 1/2/5/9/11 lords)
    l2, l11, l5, l9 = h_lord(2), h_lord(11), h_lord(5), h_lord(9)
    for a, b, lbl in [(l2, l11, "2nd–11th"), (l2, l9, "2nd–9th"), (l5, l11, "5th–11th"), (l5, l9, "5th–9th")]:
        if a != b and mutual_aspect_or_conj(a, b):
            add_yoga(
                f"Dhana Yoga ({lbl})", "Wealth", "Strong", [a, b],
                f"{lbl} lords ({a} & {b}) form a conjunction or mutual aspect",
                "Capacity for wealth accumulation, resource stewardship, and financial growth",
                "BPHS Ch. 41",
            )

    # 7. Viparita Raja Yogas (lords of 6, 8, 12 placed in 6, 8, or 12)
    vry_specs = [
        (6, "Harsha Yoga", "Overcoming adversaries, resilience, strong immunity"),
        (8, "Sarala Yoga", "Fearlessness, deep research insight, recovery from crises"),
        (12, "Vimala Yoga", "Frugality, independence, spiritual growth, peaceful exit"),
    ]
    for h_num, v_name, eff in vry_specs:
        lord = h_lord(h_num)
        lh = h_from_lagna(lord)
        if lh in (6, 8, 12):
            add_yoga(
                v_name, "Viparita Raja Yoga", "Strong", [lord],
                f"Lord of House {h_num} ({lord}) is placed in Dusthana House {lh}",
                eff, "Phaladeepika Ch. 6",
            )

    # 8. Neecha Bhanga Raja Yoga (debilitated planet with cancellation!)
    for p in SEVEN_PLANETS:
        if states[p]["dignity"] == "Debilitated":
            deb_sign = planets[p]["sign_id"]
            deb_lord = SIGN_LORDS[deb_sign]
            exalt_sign = EXALTATION[p][0]
            # Planet that gets exalted in the debilitation sign
            exalt_here = next((x for x in SEVEN_PLANETS if EXALTATION[x][0] == deb_sign), None)
            reasons = []
            if h_from_lagna(deb_lord) in (1, 4, 7, 10) or h_from_moon(deb_lord) in (1, 4, 7, 10):
                reasons.append(f"Dispositor {deb_lord} is in Kendra from Lagna/Moon")
            if exalt_here and (h_from_lagna(exalt_here) in (1, 4, 7, 10) or h_from_moon(exalt_here) in (1, 4, 7, 10)):
                reasons.append(f"Planet exalted in {SIGN_NAMES[deb_sign]} ({exalt_here}) is in Kendra from Lagna/Moon")
            if deb_lord in aspects["incoming"].get(p, []) or same_sign(deb_lord, p):
                reasons.append(f"Dispositor {deb_lord} conjoins or aspects {p}")
            if any(planets[o]["sign_id"] == exalt_sign and h_from_lagna(o) in (1, 4, 7, 10) for o in SEVEN_PLANETS):
                reasons.append(f"Lord/occupant of {p}'s exaltation sign in Kendra")
            if reasons:
                add_yoga(
                    f"Neecha Bhanga Raja Yoga ({p})", "Cancellation / Rise", "Strong", [p, deb_lord],
                    f"{p} debilitated in {SIGN_NAMES[deb_sign]}, cancelled: " + "; ".join(reasons),
                    "Initial struggle transforms into resilience, mastery, and late-blooming success",
                    "BPHS / Phaladeepika Ch. 7",
                )

    # 9. Sunapha, Anapha, Durudhara, & Kemadruma (planets in 2nd/12th from Moon excl. Sun, Rahu, Ketu)
    non_lum_nodes = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    m_2 = [p for p in non_lum_nodes if h_from_moon(p) == 2]
    m_12 = [p for p in non_lum_nodes if h_from_moon(p) == 12]
    if m_2 and m_12:
        add_yoga(
            "Durudhara Yoga", "Lunar", "Strong", ["Moon"] + m_2 + m_12,
            f"Planets flank Moon in both 2nd ({', '.join(m_2)}) and 12th ({', '.join(m_12)})",
            "Resourcefulness, emotional support, balance, and broad worldly enjoyments",
            "BPHS Ch. 37",
        )
    elif m_2:
        add_yoga(
            "Sunapha Yoga", "Lunar", "Moderate-Strong", ["Moon"] + m_2,
            f"{', '.join(m_2)} placed in 2nd from Moon",
            "Self-earned prosperity, wisdom, and steady personal standing",
            "BPHS Ch. 37",
        )
    elif m_12:
        add_yoga(
            "Anapha Yoga", "Lunar", "Moderate-Strong", ["Moon"] + m_12,
            f"{', '.join(m_12)} placed in 12th from Moon",
            "Dignified demeanor, philosophical outlook, and good health",
            "BPHS Ch. 37",
        )
    else:
        # Kemadruma check + classical cancellations
        cancels = []
        if h_from_lagna("Moon") in (1, 4, 7, 10):
            cancels.append("Moon is in Kendra from Lagna")
        if any(h_from_lagna(p) in (1, 4, 7, 10) for p in non_lum_nodes):
            cancels.append("One or more planets occupy Kendra from Lagna")
        if any(h_from_moon(p) in (1, 4, 7, 10) for p in non_lum_nodes):
            cancels.append("Planet occupies Kendra from Moon")
        add_dosha(
            "Kemadruma Yoga", "Low (if cancelled)" if cancels else "Moderate", ["Moon"],
            "No planet (excluding Sun, Rahu, Ketu) occupies the 2nd or 12th house from Moon",
            cancels, "BPHS Ch. 37 / Phaladeepika",
        )

    # 10. Vesi, Vasi, Ubhayachari (from Sun)
    s_2 = [p for p in non_lum_nodes if ((planets[p]["sign_id"] - planets["Sun"]["sign_id"]) % 12) + 1 == 2]
    s_12 = [p for p in non_lum_nodes if ((planets[p]["sign_id"] - planets["Sun"]["sign_id"]) % 12) + 1 == 12]
    if s_2 and s_12:
        add_yoga("Ubhayachari Yoga", "Solar", "Strong", ["Sun"] + s_2 + s_12, f"Planets flank Sun in 2nd ({', '.join(s_2)}) and 12th ({', '.join(s_12)})", "Balanced personality, strong leadership presence, broad support", "BPHS Ch. 38")
    elif s_2:
        add_yoga("Vesi Yoga", "Solar", "Moderate", ["Sun"] + s_2, f"{', '.join(s_2)} in 2nd from Sun", "Truthful, balanced speech, steady memory, contentment", "BPHS Ch. 38")
    elif s_12:
        add_yoga("Vasi Yoga", "Solar", "Moderate", ["Sun"] + s_12, f"{', '.join(s_12)} in 12th from Sun", "Skilled, charitable, calm authority, reflective mind", "BPHS Ch. 38")

    # 11. Amala Yoga (Natural benefic in 10th from Lagna or Moon)
    ben_10 = [p for p in ("Jupiter", "Venus", "Mercury") if h_from_lagna(p) == 10 or h_from_moon(p) == 10]
    if ben_10:
        add_yoga("Amala Yoga", "Fame / Ethics", "Moderate-Strong", ben_10, f"Benefic ({', '.join(ben_10)}) occupies 10th from Lagna or Moon", "Lasting honorable reputation, ethical career deeds, goodwill", "Phaladeepika Ch. 6")

    # 12. Adhi Yoga (Jupiter, Venus, Mercury in 6, 7, 8 from Moon)
    adhi_pls = [p for p in ("Jupiter", "Venus", "Mercury") if h_from_moon(p) in (6, 7, 8)]
    if len(adhi_pls) >= 2:
        add_yoga("Adhi Yoga", "Lunar / Authority", "Very Strong" if len(adhi_pls) == 3 else "Strong", adhi_pls, f"Benefics {', '.join(adhi_pls)} in 6th/7th/8th from Moon", "Leadership, comfort, longevity, and victory over obstacles", "BPHS Ch. 37")

    # 13. Parivartana Yoga (Mutual sign exchange between two planets)
    for i in range(len(SEVEN_PLANETS)):
        for j in range(i + 1, len(SEVEN_PLANETS)):
            p1, p2 = SEVEN_PLANETS[i], SEVEN_PLANETS[j]
            s1, s2 = planets[p1]["sign_id"], planets[p2]["sign_id"]
            if s1 in PLANET_OWNED_SIGNS[p2] and s2 in PLANET_OWNED_SIGNS[p1]:
                h1, h2 = h_from_lagna(p1), h_from_lagna(p2)
                if h1 in (6, 8, 12) or h2 in (6, 8, 12):
                    ptype = "Dainya Parivartana"
                elif h1 == 3 or h2 == 3:
                    ptype = "Khala Parivartana"
                else:
                    ptype = "Maha Parivartana"
                add_yoga(
                    f"{ptype} ({p1}↔{p2})", "Exchange", "Strong" if ptype == "Maha Parivartana" else "Moderate",
                    [p1, p2], f"{p1} in {SIGN_NAMES[s1]} (H{h1}) exchanges signs with {p2} in {SIGN_NAMES[s2]} (H{h2})",
                    "Strong mutual reinforcement binding the affairs of both houses together", "Mantreshwara / Phaladeepika",
                )

    # 14. Key Doshas (with classical cancellations!)
    # 14a. Kuja / Manglik Dosha (Mars in 1, 2, 4, 7, 8, 12 from Lagna, Moon, Venus)
    m_lag = h_from_lagna("Mars")
    m_moon = h_from_moon("Mars")
    m_ven = ((planets["Mars"]["sign_id"] - planets["Venus"]["sign_id"]) % 12) + 1
    kuja_houses = {1, 2, 4, 7, 8, 12}
    kuja_hits = []
    if m_lag in kuja_houses:
        kuja_hits.append(f"H{m_lag} from Lagna")
    if m_moon in kuja_houses:
        kuja_hits.append(f"H{m_moon} from Moon")
    if m_ven in kuja_houses:
        kuja_hits.append(f"H{m_ven} from Venus")
    if kuja_hits:
        cancels = []
        if planets["Mars"]["sign_id"] in (0, 7, 9):
            cancels.append(f"Mars is in own/exalted sign ({planets['Mars']['sign']})")
        if m_lag == 2 and planets["Mars"]["sign_id"] in (2, 5):
            cancels.append("Mars in 2nd in Gemini/Virgo")
        if m_lag == 12 and planets["Mars"]["sign_id"] in (1, 6):
            cancels.append("Mars in 12th in Taurus/Libra")
        if m_lag == 4 and planets["Mars"]["sign_id"] in (0, 7):
            cancels.append("Mars in 4th in Aries/Scorpio")
        if m_lag == 7 and planets["Mars"]["sign_id"] in (3, 9):
            cancels.append("Mars in 7th in Cancer/Capricorn")
        if m_lag == 8 and planets["Mars"]["sign_id"] in (8, 11):
            cancels.append("Mars in 8th in Sagittarius/Pisces")
        if "Jupiter" in aspects["incoming"].get("Mars", []) or same_sign("Jupiter", "Mars"):
            cancels.append("Jupiter conjoins or aspects Mars")
        sev = "Mild" if len(kuja_hits) == 1 else ("Moderate" if len(kuja_hits) == 2 else "Notable")
        if cancels:
            sev = "Cancelled / Mild"
        add_dosha(
            "Kuja / Manglik Dosha", sev, ["Mars"],
            "Mars occupies: " + ", ".join(kuja_hits), cancels,
            "Muhurta Chintamani / South & North Indian classical texts",
        )

    # 14b. Kala Sarpa / Kala Amrita Check (with scholarly caveat!)
    r_lon = planets["Rahu"]["longitude"]
    k_lon = planets["Ketu"]["longitude"]
    in_rahu_to_ketu = all(0.0 < ((planets[p]["longitude"] - r_lon) % 360.0) < 180.0 for p in SEVEN_PLANETS)
    in_ketu_to_rahu = all(0.0 < ((planets[p]["longitude"] - k_lon) % 360.0) < 180.0 for p in SEVEN_PLANETS)
    if in_rahu_to_ketu or in_ketu_to_rahu:
        cancels = []
        if any(same_sign(p, "Rahu") or same_sign(p, "Ketu") for p in SEVEN_PLANETS):
            cancels.append("Partial break: planet conjoins Rahu/Ketu axis")
        add_dosha(
            "Kala Sarpa Yoga" if in_rahu_to_ketu else "Kala Amrita Yoga",
            "Partial / Noted" if cancels else "Full Axis",
            ["Rahu", "Ketu"],
            "All 7 classical planets fall on one side of the Rahu–Ketu nodal axis",
            cancels,
            "Later/modern Jyotish compilation (not explicitly named in BPHS — treat reflectively)",
        )

    # 14c. Conjunction-based combinations (Guru-Chandal, Grahan, Angarak, Shrapit)
    if same_sign("Jupiter", "Rahu"):
        add_dosha("Guru-Chandal Yoga", "Moderate", ["Jupiter", "Rahu"], f"Jupiter and Rahu conjoin in {planets['Jupiter']['sign']} (H{h_from_lagna('Jupiter')})", [], "Traditional Jyotish (often confers unconventional wisdom)")
    if same_sign("Sun", "Rahu") or same_sign("Moon", "Rahu") or same_sign("Sun", "Ketu") or same_sign("Moon", "Ketu"):
        lum = "Sun" if same_sign("Sun", "Rahu") or same_sign("Sun", "Ketu") else "Moon"
        node = "Rahu" if same_sign(lum, "Rahu") else "Ketu"
        add_dosha("Grahan Yoga", "Moderate", [lum, node], f"{lum} and {node} conjoin in {planets[lum]['sign']}", [], "Traditional Jyotish")
    if same_sign("Mars", "Rahu"):
        add_dosha("Angarak Yoga", "Moderate", ["Mars", "Rahu"], f"Mars and Rahu conjoin in {planets['Mars']['sign']} (H{h_from_lagna('Mars')})", [], "Traditional Jyotish (intense drive; channel constructively)")
    if same_sign("Saturn", "Rahu"):
        add_dosha(
            "Shrapit Yoga",
            "Moderate",
            ["Saturn", "Rahu"],
            f"Saturn and Rahu conjoin in {planets['Saturn']['sign']} (H{h_from_lagna('Saturn')})",
            [],
            "Later traditional compilation (not explicitly named in BPHS — read constructively as patience, structure & clear boundaries)",
        )

    return {
        "yogas": yogas,
        "doshas": doshas,
        "summary": {
            "total_yogas": len(yogas),
            "total_doshas": len(doshas),
            "active_doshas": sum(1 for d in doshas if not d["is_cancelled"]),
        },
    }
