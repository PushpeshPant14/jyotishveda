"""Classical Vedic Dasha systems (Timing of Events).

Includes:
- Vimshottari Dasha (120 years: MD, AD, PD + exact birth balance)
- Yogini Dasha (36 years: MD, AD)
- Ashtottari Dasha (108 years: MD, AD + classical applicability check)
- Conditional Nakshatra Dashas (Shodshottari, Dwisaptati Sama, Shatatrimshat Sama,
  Chaturashiti Sama, Shastihayani, Panchottari) with eligibility detection
- Jaimini Chara Dasha (K.N. Rao method: MD, AD)
- Active period lookup for any target date
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from .constants import (
    ASHTOTTARI_ORDER,
    DEBILITATION,
    EXALTATION,
    NAKSHATRA_SPAN,
    SIGN_LORDS,
    SIGN_NAMES,
    VIMSHOTTARI_ORDER,
    YOGINI_ORDER,
)
from .ephemeris import jd_to_utc, norm360


def _iso_date(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d")


def _find_active_period(periods: List[Dict[str, Any]], ref_dt: datetime) -> Optional[Dict[str, Any]]:
    ref_iso = ref_dt.strftime("%Y-%m-%d")
    for p in periods:
        if p["start"] <= ref_iso < p["end"]:
            return p
    return None


def compute_vimshottari(
    moon_lon: float,
    birth_utc: datetime,
    year_days: float = 365.25,
    ref_utc: Optional[datetime] = None,
    include_pd: bool = True,
) -> Dict[str, Any]:
    """Exact Vimshottari Dasha (120 years) from Moon's sidereal longitude."""
    ref = ref_utc or datetime.now(timezone.utc)
    nak_idx = int(norm360(moon_lon) // NAKSHATRA_SPAN) % 27
    deg_in_nak = norm360(moon_lon) - nak_idx * NAKSHATRA_SPAN
    elapsed_frac = deg_in_nak / NAKSHATRA_SPAN
    rem_frac = 1.0 - elapsed_frac

    # Starting lord index in VIMSHOTTARI_ORDER (cycles every 9 nakshatras)
    start_idx = nak_idx % 9
    first_lord, first_years = VIMSHOTTARI_ORDER[start_idx]
    balance_years = first_years * rem_frac

    def _build_sub(parent_lord: str, parent_start: datetime, parent_years: float, level: int) -> List[Dict[str, Any]]:
        s_idx = next(i for i, (l, _) in enumerate(VIMSHOTTARI_ORDER) if l == parent_lord)
        subs: List[Dict[str, Any]] = []
        cursor = parent_start
        for k in range(9):
            l_name, l_yrs = VIMSHOTTARI_ORDER[(s_idx + k) % 9]
            dur_yrs = parent_years * (l_yrs / 120.0)
            dur_days = dur_yrs * year_days
            end_dt = cursor + timedelta(days=dur_days)
            item: Dict[str, Any] = {
                "lord": l_name,
                "start": _iso_date(cursor),
                "end": _iso_date(end_dt),
                "years": round(dur_yrs, 4),
            }
            if level == 2 and include_pd:
                # Only attach PD lazily for active/nearby AD or all (9*9*9=729 is tiny!)
                item["pratyantardashas"] = _build_sub(l_name, cursor, dur_yrs, 3)
            subs.append(item)
            cursor = end_dt
        return subs

    mahadashas: List[Dict[str, Any]] = []
    # For the birth Mahadasha, compute theoretical start BEFORE birth so Antardashas align classically!
    theoretical_start = birth_utc - timedelta(days=(first_years * elapsed_frac) * year_days)
    cursor = theoretical_start

    for k in range(9):
        lord, yrs = VIMSHOTTARI_ORDER[(start_idx + k) % 9]
        end_dt = cursor + timedelta(days=yrs * year_days)
        effective_start = birth_utc if k == 0 else cursor
        ads_raw = _build_sub(lord, cursor, yrs, 2)
        # Filter Antardashas to those ending after birth
        ads = [a for a in ads_raw if a["end"] > _iso_date(birth_utc)] if k == 0 else ads_raw
        if k == 0 and ads:
            ads[0] = {**ads[0], "start": _iso_date(birth_utc), "is_birth_balance": True}

        mahadashas.append({
            "lord": lord,
            "start": _iso_date(effective_start),
            "end": _iso_date(end_dt),
            "full_years": yrs,
            "is_birth_balance": (k == 0),
            "antardashas": ads,
        })
        cursor = end_dt

    # Find active MD / AD / PD at ref_utc
    active_md = _find_active_period(mahadashas, ref)
    active_ad = _find_active_period(active_md["antardashas"], ref) if active_md else None
    active_pd = _find_active_period(active_ad.get("pratyantardashas", []), ref) if active_ad else None

    return {
        "system": "Vimshottari (120 Years)",
        "year_days": year_days,
        "birth_balance": {
            "lord": first_lord,
            "years": round(balance_years, 4),
            "remaining_pct": round(rem_frac * 100.0, 2),
            "human": _years_to_ymd(balance_years),
        },
        "mahadashas": mahadashas,
        "active": {
            "ref_date": _iso_date(ref),
            "mahadasha": active_md["lord"] if active_md else None,
            "antardasha": active_ad["lord"] if active_ad else None,
            "pratyantardasha": active_pd["lord"] if active_pd else None,
            "md_end": active_md["end"] if active_md else None,
            "ad_end": active_ad["end"] if active_ad else None,
            "pd_end": active_pd["end"] if active_pd else None,
        },
    }


def _years_to_ymd(years: float) -> str:
    y = int(years)
    rem_m = (years - y) * 12.0
    m = int(rem_m)
    d = int(round((rem_m - m) * 30.0))
    if d >= 30:
        d -= 30
        m += 1
    if m >= 12:
        m -= 12
        y += 1
    return f"{y}y {m}m {d}d"


def compute_yogini(
    moon_lon: float,
    birth_utc: datetime,
    year_days: float = 365.25,
    ref_utc: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Yogini Dasha (36 years, 3 cycles = 108 years coverage)."""
    ref = ref_utc or datetime.now(timezone.utc)
    nak_idx = int(norm360(moon_lon) // NAKSHATRA_SPAN) % 27
    deg_in_nak = norm360(moon_lon) - nak_idx * NAKSHATRA_SPAN
    elapsed_frac = deg_in_nak / NAKSHATRA_SPAN

    # Classical formula: (Nakshatra_1based + 3) mod 8; 0 -> 8 (Sankata)
    start_idx = ((nak_idx + 1 + 3) - 1) % 8
    first_name, first_lord, first_years = YOGINI_ORDER[start_idx]
    cursor = birth_utc - timedelta(days=first_years * elapsed_frac * year_days)

    periods: List[Dict[str, Any]] = []
    # Run 3 full cycles (108 years)
    for k in range(24):
        y_name, y_lord, yrs = YOGINI_ORDER[(start_idx + k) % 8]
        end_dt = cursor + timedelta(days=yrs * year_days)
        eff_start = birth_utc if k == 0 else cursor
        # Antardashas
        ads = []
        ad_cursor = cursor
        for j in range(8):
            an, al, ay = YOGINI_ORDER[(start_idx + k + j) % 8]
            ad_days = (yrs * (ay / 36.0)) * year_days
            ad_end = ad_cursor + timedelta(days=ad_days)
            if k > 0 or ad_end > birth_utc:
                ads.append({
                    "yogini": an,
                    "lord": al,
                    "start": _iso_date(max(ad_cursor, birth_utc) if k == 0 else ad_cursor),
                    "end": _iso_date(ad_end),
                })
            ad_cursor = ad_end

        periods.append({
            "yogini": y_name,
            "lord": y_lord,
            "start": _iso_date(eff_start),
            "end": _iso_date(end_dt),
            "years": yrs,
            "antardashas": ads,
        })
        cursor = end_dt

    active_md = _find_active_period(periods, ref)
    active_ad = _find_active_period(active_md["antardashas"], ref) if active_md else None

    return {
        "system": "Yogini (36-Year Cycle)",
        "birth_balance": {
            "yogini": first_name,
            "lord": first_lord,
            "human": _years_to_ymd(first_years * (1.0 - elapsed_frac)),
        },
        "mahadashas": periods,
        "active": {
            "mahadasha": f"{active_md['yogini']} ({active_md['lord']})" if active_md else None,
            "antardasha": f"{active_ad['yogini']} ({active_ad['lord']})" if active_ad else None,
            "md_end": active_md["end"] if active_md else None,
        },
    }


def _ashtottari_lord_index(nak_idx: int) -> tuple[int, float]:
    """Ashtottari mapping starting from Ardra (index 5) across 28-nakshatra scheme (incl. Abhijit).
    Groups of nakshatras:
    Ardra(4)->Sun, Punarvasu(3)->Moon, etc. Standard 27-nakshatra grouping:
    """
    # Using classical 27-nakshatra (omitting Abhijit) BPHS/North-Indian grouping:
    # Sun: Ardra(5), Punarvasu(6), Pushya(7), Ashlesha(8) [4]
    # Moon: Magha(9), P.Phal(10), U.Phal(11) [3]
    # Mars: Hasta(12), Chitra(13), Swati(14), Vishakha(15) [4]
    # Mercury: Anuradha(16), Jyeshtha(17), Mula(18) [3]
    # Saturn: P.Ash(19), U.Ash(20), Shravana(21), Dhanishta(22) [4]
    # Jupiter: Shatabhisha(23), P.Bhad(24), U.Bhad(25) [3]
    # Rahu: Revati(26), Ashwini(0), Bharani(1) [3]
    # Venus: Krittika(2), Rohini(3), Mrigashira(4) [3]
    groups = [
        (0, [5, 6, 7, 8]),
        (1, [9, 10, 11]),
        (2, [12, 13, 14, 15]),
        (3, [16, 17, 18]),
        (4, [19, 20, 21, 22]),
        (5, [23, 24, 25]),
        (6, [26, 0, 1]),
        (7, [2, 3, 4]),
    ]
    for g_idx, naks in groups:
        if nak_idx in naks:
            return g_idx, (naks.index(nak_idx), len(naks))
    return 0, (0, 4)


def compute_ashtottari(
    moon_lon: float,
    birth_utc: datetime,
    asc_sign_id: Optional[int],
    rahu_sign_id: Optional[int],
    is_day: bool,
    paksha_is_shukla: bool,
    year_days: float = 365.25,
    ref_utc: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Ashtottari Dasha (108 years, no Ketu) with classical applicability check."""
    ref = ref_utc or datetime.now(timezone.utc)
    applicable_reasons: List[str] = []
    if is_day and not paksha_is_shukla:
        applicable_reasons.append("Day birth during Krishna Paksha (waxing/waning rule)")
    if (not is_day) and paksha_is_shukla:
        applicable_reasons.append("Night birth during Shukla Paksha")
    if asc_sign_id is not None and rahu_sign_id is not None:
        rahu_house = ((rahu_sign_id - asc_sign_id) % 12) + 1
        if rahu_house in (1, 4, 5, 7, 9, 10):
            applicable_reasons.append(f"Rahu is in Kendra/Trikona (House {rahu_house}) from Lagna")

    nak_idx = int(norm360(moon_lon) // NAKSHATRA_SPAN) % 27
    deg_in_nak = norm360(moon_lon) - nak_idx * NAKSHATRA_SPAN
    nak_frac = deg_in_nak / NAKSHATRA_SPAN

    start_idx, (pos_in_grp, grp_len) = _ashtottari_lord_index(nak_idx)
    elapsed_frac = (pos_in_grp + nak_frac) / grp_len
    first_lord, first_yrs = ASHTOTTARI_ORDER[start_idx]
    cursor = birth_utc - timedelta(days=first_yrs * elapsed_frac * year_days)

    periods: List[Dict[str, Any]] = []
    for k in range(8):
        lord, yrs = ASHTOTTARI_ORDER[(start_idx + k) % 8]
        end_dt = cursor + timedelta(days=yrs * year_days)
        eff_start = birth_utc if k == 0 else cursor
        ads = []
        ad_cursor = cursor
        for j in range(8):
            al, ay = ASHTOTTARI_ORDER[(start_idx + k + j) % 8]
            ad_end = ad_cursor + timedelta(days=(yrs * ay / 108.0) * year_days)
            if k > 0 or ad_end > birth_utc:
                ads.append({
                    "lord": al,
                    "start": _iso_date(max(ad_cursor, birth_utc) if k == 0 else ad_cursor),
                    "end": _iso_date(ad_end),
                })
            ad_cursor = ad_end
        periods.append({
            "lord": lord,
            "start": _iso_date(eff_start),
            "end": _iso_date(end_dt),
            "years": yrs,
            "antardashas": ads,
        })
        cursor = end_dt

    active_md = _find_active_period(periods, ref)
    active_ad = _find_active_period(active_md["antardashas"], ref) if active_md else None

    return {
        "system": "Ashtottari (108 Years)",
        "is_applicable": len(applicable_reasons) > 0,
        "applicability_reasons": applicable_reasons or ["Classical BPHS conditions (Rahu in K/T or Day-Krishna / Night-Shukla) not strictly met; shown for reference."],
        "birth_balance": {
            "lord": first_lord,
            "human": _years_to_ymd(first_yrs * (1.0 - elapsed_frac)),
        },
        "mahadashas": periods,
        "active": {
            "mahadasha": active_md["lord"] if active_md else None,
            "antardasha": active_ad["lord"] if active_ad else None,
            "md_end": active_md["end"] if active_md else None,
        },
    }


def check_conditional_dashas(
    planets: Dict[str, Dict[str, Any]],
    asc_sign_id: int,
    moon_lon: float,
    is_day: bool,
    paksha_is_shukla: bool,
) -> List[Dict[str, Any]]:
    """Evaluate classical BPHS Ch. 46 conditional Nakshatra Dasha eligibility."""
    def _house(p_name: str) -> int:
        return ((planets[p_name]["sign_id"] - asc_sign_id) % 12) + 1

    lagna_lord = SIGN_LORDS[asc_sign_id]
    seventh_lord = SIGN_LORDS[(asc_sign_id + 6) % 12]
    tenth_lord = SIGN_LORDS[(asc_sign_id + 9) % 12]
    lagna_lord_h = _house(lagna_lord)
    seventh_lord_h = _house(seventh_lord)
    tenth_lord_h = _house(tenth_lord)

    results = [
        {
            "name": "Shodshottari Dasha (116 yrs)",
            "applicable": (is_day and not paksha_is_shukla) or ((not is_day) and paksha_is_shukla),
            "condition": "Day birth in Krishna Paksha OR Night birth in Shukla Paksha (BPHS)",
        },
        {
            "name": "Dwisaptati Sama Dasha (72 yrs)",
            "applicable": (lagna_lord_h == 7) or (seventh_lord_h == 1),
            "condition": f"Lagna lord ({lagna_lord} in H{lagna_lord_h}) in 7th OR 7th lord ({seventh_lord} in H{seventh_lord_h}) in 1st",
        },
        {
            "name": "Shatatrimshat Sama Dasha (36 yrs)",
            "applicable": (is_day and asc_sign_id % 2 == 0) or ((not is_day) and asc_sign_id % 2 == 1),
            "condition": "Day birth in odd Lagna OR Night birth in even Lagna",
        },
        {
            "name": "Chaturashiti Sama Dasha (84 yrs)",
            "applicable": tenth_lord_h == 10,
            "condition": f"10th lord ({tenth_lord}) placed in the 10th house (currently H{tenth_lord_h})",
        },
        {
            "name": "Panchottari Dasha (105 yrs)",
            "applicable": asc_sign_id == 3,
            "condition": "Cancer Lagna (and Cancer D12)",
        },
        {
            "name": "Shastihayani Dasha (60 yrs)",
            "applicable": _house("Sun") == 1,
            "condition": f"Sun placed in Ascendant/1st house (currently H{_house('Sun')})",
        },
        {
            "name": "Dwadasottari Dasha (112 yrs)",
            "applicable": planets["Venus"]["sign_id"] in (1, 6),  # Taurus/Libra Lagna Navamsa simplified note
            "condition": "Lagna in Venus's Navamsa (check D9 Ascendant in Vargas tab)",
        },
    ]
    return results


def compute_jaimini_chara_dasha(
    planets: Dict[str, Dict[str, Any]],
    asc_sign_id: int,
    birth_utc: datetime,
    year_days: float = 365.25,
    ref_utc: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Jaimini Chara Dasha (K.N. Rao method) — sign-based rashi dasha.

    - Sequence direction: based on 9th sign from Lagna!
      Direct (Savya): Aries, Taurus, Gemini, Libra, Scorpio, Sagittarius
      Reverse (Apasavya): Cancer, Leo, Virgo, Capricorn, Aquarius, Pisces
    - Dual lordships: Scorpio (Mars/Ketu), Aquarius (Saturn/Rahu) — K.N. Rao picks stronger co-lord.
    - Duration: count from sign to lord (minus 1); +1 if lord exalted, -1 if debilitated;
      if lord in own sign -> 12 years.
    """
    ref = ref_utc or datetime.now(timezone.utc)
    direct_signs = {0, 1, 2, 6, 7, 8}  # Ar, Ta, Ge, Li, Sc, Sg
    ninth_sign = (asc_sign_id + 8) % 12
    is_direct = ninth_sign in direct_signs

    def _effective_lord(s_id: int) -> str:
        if s_id == 7:  # Scorpio: Mars vs Ketu
            return _pick_stronger_colord("Mars", "Ketu", s_id)
        if s_id == 10:  # Aquarius: Saturn vs Rahu
            return _pick_stronger_colord("Saturn", "Rahu", s_id)
        return SIGN_LORDS[s_id]

    def _pick_stronger_colord(p1: str, p2: str, own_s: int) -> str:
        s1 = planets[p1]["sign_id"]
        s2 = planets[p2]["sign_id"]
        if s1 == own_s and s2 != own_s:
            return p2  # Classic Jaimini: if one in own sign, pick the other
        if s2 == own_s and s1 != own_s:
            return p1
        # Compare number of planets conjoining
        c1 = sum(1 for x in planets if planets[x]["sign_id"] == s1 and x != p1)
        c2 = sum(1 for x in planets if planets[x]["sign_id"] == s2 and x != p2)
        if c1 != c2:
            return p1 if c1 > c2 else p2
        # Compare degree within sign
        return p1 if planets[p1]["degree"] >= planets[p2]["degree"] else p2

    def _sign_years(s_id: int) -> int:
        lord = _effective_lord(s_id)
        l_sign = planets[lord]["sign_id"]
        if l_sign == s_id:
            return 12
        if s_id in direct_signs:
            cnt = (l_sign - s_id) % 12
        else:
            cnt = (s_id - l_sign) % 12
        yrs = cnt  # since counting from sign to lord minus 1 equals modular distance!
        if l_sign == EXALTATION[lord][0]:
            yrs += 1
        elif l_sign == DEBILITATION[lord][0]:
            yrs -= 1
        if yrs <= 0:
            yrs = 12
        return min(12, max(1, yrs))

    # Build 2 full cycles (24 signs) so we cover full lifetime (~120+ yrs)
    seq = [((asc_sign_id + i) % 12) if is_direct else ((asc_sign_id - i) % 12) for i in range(12)]
    periods: List[Dict[str, Any]] = []
    cursor = birth_utc
    for cycle in range(2):
        for s_id in seq:
            yrs = _sign_years(s_id)
            end_dt = cursor + timedelta(days=yrs * year_days)
            # Antardashas: 12 equal parts starting from next sign (or prev if indirect)
            ad_seq = [((s_id + k) % 12) if (s_id in direct_signs) else ((s_id - k) % 12) for k in range(1, 13)]
            ad_dur = (yrs / 12.0) * year_days
            ads = []
            ad_cursor = cursor
            for ad_s in ad_seq:
                ad_end = ad_cursor + timedelta(days=ad_dur)
                ads.append({
                    "sign_id": ad_s,
                    "sign": SIGN_NAMES[ad_s],
                    "start": _iso_date(ad_cursor),
                    "end": _iso_date(ad_end),
                })
                ad_cursor = ad_end

            periods.append({
                "cycle": cycle + 1,
                "sign_id": s_id,
                "sign": SIGN_NAMES[s_id],
                "lord_used": _effective_lord(s_id),
                "years": yrs,
                "start": _iso_date(cursor),
                "end": _iso_date(end_dt),
                "antardashas": ads,
            })
            cursor = end_dt

    active_md = _find_active_period(periods, ref)
    active_ad = _find_active_period(active_md["antardashas"], ref) if active_md else None

    return {
        "system": "Jaimini Chara Dasha (K.N. Rao)",
        "direction": "Direct (Savya)" if is_direct else "Reverse (Apasavya)",
        "ninth_sign_driver": SIGN_NAMES[ninth_sign],
        "mahadashas": periods,
        "active": {
            "mahadasha": active_md["sign"] if active_md else None,
            "antardasha": active_ad["sign"] if active_ad else None,
            "md_end": active_md["end"] if active_md else None,
        },
    }
