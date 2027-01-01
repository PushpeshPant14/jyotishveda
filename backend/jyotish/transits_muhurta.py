"""Gochara (Transits), Prashna (Horary), and Muhurta (Electional) scanner."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

from .constants import NAVAGRAHA, SEVEN_PLANETS, SIGN_LORDS, SIGN_NAMES, TARA_NAMES
from .ephemeris import calc_all_planets, calc_houses, calc_sunrise_sunset, local_to_utc, make_context, utc_to_jd
from .nadi_tajika_lalkitab import _tajika_aspect_info
from .panchanga import compute_panchanga

# Classical Gochara favorable houses FROM NATAL MOON + Vedha obstruction house!
# Format: planet -> {favorable_house: vedha_house_or_None}
GOCHARA_VEDHA: Dict[str, Dict[int, Optional[int]]] = {
    "Sun": {3: 9, 6: 12, 10: 4, 11: 5},
    "Moon": {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
    "Mars": {3: 12, 6: 9, 11: 5},
    "Mercury": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12},
    "Jupiter": {2: 12, 5: 4, 7: 3, 9: 10, 11: 8},
    "Venus": {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 11: 3, 12: 6},
    "Saturn": {3: 12, 6: 9, 11: 5},
    "Rahu": {3: 12, 6: 9, 11: 5},
    "Ketu": {3: 12, 6: 9, 11: 5},
}


def compute_transits(
    natal_planets: Dict[str, Dict[str, Any]],
    natal_asc_sign_id: Optional[int],
    natal_bav: Optional[Dict[str, Any]],
    natal_sav: Optional[List[int]],
    transit_dt_utc: datetime,
    ayanamsa: str = "lahiri",
    node_mode: str = "mean",
) -> Dict[str, Any]:
    """Compute Gochara overlay, Vedha checks, Sade Sati/Dhaiya, Double Transit, and Tara/Chandra Bala."""
    ctx = make_context(ayanamsa)
    jd = utc_to_jd(transit_dt_utc)
    t_planets = calc_all_planets(jd, ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)

    moon_sign = natal_planets["Moon"]["sign_id"]
    moon_nak = natal_planets["Moon"]["nakshatra_id"]
    t_moon_nak = t_planets["Moon"]["nakshatra_id"]
    t_moon_sign = t_planets["Moon"]["sign_id"]

    t_house_from_moon = {p: ((t_planets[p]["sign_id"] - moon_sign) % 12) + 1 for p in NAVAGRAHA}
    occupied_from_moon: Dict[int, List[str]] = {h: [] for h in range(1, 13)}
    for p, h in t_house_from_moon.items():
        occupied_from_moon[h].append(p)

    rows: List[Dict[str, Any]] = []
    for p in NAVAGRAHA:
        tp = t_planets[p]
        hm = t_house_from_moon[p]
        hl = ((tp["sign_id"] - natal_asc_sign_id) % 12) + 1 if natal_asc_sign_id is not None else None
        rules = GOCHARA_VEDHA[p]
        is_fav = hm in rules
        vedha_h = rules.get(hm)
        obstructors = []
        if is_fav and vedha_h is not None:
            # Classical exceptions: Sun-Saturn and Moon-Mercury do NOT cause mutual Vedha
            for o in occupied_from_moon[vedha_h]:
                if o == p:
                    continue
                if {p, o} in ({"Sun", "Saturn"}, {"Moon", "Mercury"}):
                    continue
                obstructors.append(o)
        bav_pts = natal_bav[p]["bindus"][tp["sign_id"]] if (natal_bav and p in natal_bav) else None
        sav_pts = natal_sav[tp["sign_id"]] if natal_sav else None
        rows.append({
            "planet": p,
            "transit_sign": tp["sign"],
            "dms": tp["dms"],
            "nakshatra": tp["nakshatra"],
            "is_retrograde": tp["is_retrograde"],
            "house_from_moon": hm,
            "house_from_lagna": hl,
            "gochara_favorable": is_fav,
            "vedha_house": vedha_h,
            "vedha_by": obstructors,
            "net_status": (
                "Obstructed (Vedha)" if (is_fav and obstructors)
                else "Favorable" if is_fav
                else "Challenging / Neutral"
            ),
            "bav_bindus": bav_pts,
            "sav_bindus": sav_pts,
        })

    # Sade Sati & Dhaiya (Panoti) check for Saturn from natal Moon
    sat_hm = t_house_from_moon["Saturn"]
    if sat_hm == 12:
        sade_sati = {"active": True, "phase": "Rising (1st Phase — 12th from Moon)", "note": "Focus on inner preparation, rest, budgeting, and release of clutter."}
    elif sat_hm == 1:
        sade_sati = {"active": True, "phase": "Peak (2nd Phase — Janma Shani)", "note": "Core accountability, restructuring, and disciplined personal growth."}
    elif sat_hm == 2:
        sade_sati = {"active": True, "phase": "Setting (3rd Phase — 2nd from Moon)", "note": "Consolidating lessons around finances, speech, and family foundations."}
    elif sat_hm in (4, 8):
        sade_sati = {"active": False, "phase": f"Dhaiya / Kantaka Shani ({sat_hm}th from Moon)", "note": "2.5-year focused Saturn cycle bringing structural adjustments."}
    else:
        sade_sati = {"active": False, "phase": "Inactive", "note": f"Saturn transits House {sat_hm} from natal Moon."}

    # Double Transit (K.N. Rao): houses simultaneously aspected by transit Jupiter (1/5/7/9) & Saturn (1/3/7/10)
    jup_s = t_planets["Jupiter"]["sign_id"]
    sat_s = t_planets["Saturn"]["sign_id"]
    jup_hits = {(jup_s + o) % 12 for o in (0, 4, 6, 8)}
    sat_hits = {(sat_s + o) % 12 for o in (0, 2, 6, 9)}
    double_signs = sorted(jup_hits & sat_hits)
    double_transit = [
        {
            "sign": SIGN_NAMES[s],
            "house_from_lagna": ((s - natal_asc_sign_id) % 12) + 1 if natal_asc_sign_id is not None else None,
            "house_from_moon": ((s - moon_sign) % 12) + 1,
        }
        for s in double_signs
    ]

    # Tara Bala & Chandra Bala right now
    tara_idx = ((t_moon_nak - moon_nak) % 27) % 9
    tara_name, tara_desc = TARA_NAMES[tara_idx]
    chandra_h = ((t_moon_sign - moon_sign) % 12) + 1
    chandra_ok = chandra_h not in (6, 8, 12)

    return {
        "transit_utc": transit_dt_utc.isoformat(),
        "rows": rows,
        "sade_sati": sade_sati,
        "double_transit": double_transit,
        "tara_bala": {"tara": tara_name, "description": tara_desc, "favorable": tara_idx in (1, 3, 5, 7, 8)},
        "chandra_bala": {"house_from_moon": chandra_h, "favorable": chandra_ok},
    }


def compute_prashna(
    lat: float,
    lon: float,
    tz_name: str,
    query_house: int = 7,
    question: str = "",
    dt_utc: Optional[datetime] = None,
    ayanamsa: str = "lahiri",
    node_mode: str = "mean",
) -> Dict[str, Any]:
    """Cast a classical Tajika/Parashari Prashna (Horary) chart for the question moment."""
    now = dt_utc or datetime.now(timezone.utc)
    ctx = make_context(ayanamsa)
    jd = utc_to_jd(now)
    planets = calc_all_planets(jd, ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)
    houses = calc_houses(jd, lat, lon, ayanamsa=ayanamsa, house_system="whole_sign", ctx=ctx)
    asc_s = houses["ascendant"]["sign_id"]
    panch = compute_panchanga(jd, lat, lon, tz_name, ayanamsa=ayanamsa, ctx=ctx, include_boundaries=False)

    lagnesha = SIGN_LORDS[asc_s]
    karyesha = SIGN_LORDS[(asc_s + query_house - 1) % 12]
    aspect = _tajika_aspect_info(
        lagnesha, planets[lagnesha]["longitude"], planets[lagnesha]["speed_lon"],
        karyesha, planets[karyesha]["longitude"], planets[karyesha]["speed_lon"],
    )

    moon_h = ((planets["Moon"]["sign_id"] - asc_s) % 12) + 1
    lagnesha_h = ((planets[lagnesha]["sign_id"] - asc_s) % 12) + 1
    karyesha_h = ((planets[karyesha]["sign_id"] - asc_s) % 12) + 1

    # Indicative traditional synthesis
    signals = []
    if lagnesha == karyesha:
        signals.append("Lagnesha and Karyesha are the same planet — direct strong connection with the matter asked.")
    elif aspect and "Ithasala" in aspect["yoga"] and aspect["nature"] == "Favorable":
        signals.append(f"Positive {aspect['yoga']} ({aspect['aspect']}, orb {aspect['orb']}°) between Lagnesha ({lagnesha}) and Karyesha ({karyesha}) indicates favorable momentum.")
    elif aspect and "Ithasala" in aspect["yoga"]:
        signals.append(f"Applying {aspect['yoga']} ({aspect['aspect']}, orb {aspect['orb']}°) indicates effort or friction before resolution.")
    elif aspect and "Eshrafa" in aspect["yoga"]:
        signals.append(f"Separating {aspect['yoga']} ({aspect['aspect']}) suggests the critical moment may already be passing.")
    else:
        signals.append("No direct Tajika Ithasala/Eshrafa between Lagnesha and Karyesha; examine Moon's next aspect and Dasha context.")

    if moon_h in (1, 4, 5, 7, 9, 10, 11):
        signals.append(f"Prashna Moon occupies supportive House {moon_h} ({planets['Moon']['sign']}).")
    else:
        signals.append(f"Prashna Moon in House {moon_h} ({planets['Moon']['sign']}) advises patience and verifying facts.")

    return {
        "question": question,
        "query_house": query_house,
        "moment_utc": now.isoformat(),
        "ascendant": houses["ascendant"],
        "planets": planets,
        "panchanga_snapshot": {
            "tithi": panch["tithi"]["name"],
            "paksha": panch["tithi"]["paksha"],
            "nakshatra": panch["nakshatra"]["name"],
            "vara": panch["vara"]["name"],
            "yoga": panch["yoga"]["name"],
        },
        "lagnesha": {"planet": lagnesha, "house": lagnesha_h, "sign": planets[lagnesha]["sign"]},
        "karyesha": {"planet": karyesha, "house": karyesha_h, "sign": planets[karyesha]["sign"]},
        "tajika_link": aspect,
        "moon_house": moon_h,
        "signals": signals,
        "note": "Prashna is traditionally used for reflective timing and perspective, not guaranteed predictions.",
    }


def scan_muhurta(
    start_date_iso: str,
    days: int,
    lat: float,
    lon: float,
    tz_name: str,
    natal_moon_nak_id: Optional[int] = None,
    natal_moon_sign_id: Optional[int] = None,
    ayanamsa: str = "lahiri",
) -> Dict[str, Any]:
    """Scan up to 14 consecutive days for classical Muhurta quality scores & clean windows."""
    days = max(1, min(days, 14))
    y, m, d = [int(x) for x in start_date_iso.split("-")]
    ctx = make_context(ayanamsa)
    results: List[Dict[str, Any]] = []

    auspicious_naks = {"Rohini", "Mrigashira", "Punarvasu", "Pushya", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Anuradha", "Uttara Ashadha", "Shravana", "Dhanishta", "Uttara Bhadrapada", "Revati", "Ashwini"}
    rikta_tithis = {4, 9, 14, 19, 24, 29}  # Chaturthi, Navami, Chaturdashi

    for i in range(days):
        dt_local = datetime(y, m, d) + timedelta(days=i)
        utc_dt, _ = local_to_utc(dt_local.year, dt_local.month, dt_local.day, 10, 0, 0, tz_name)
        jd = utc_to_jd(utc_dt)
        st = calc_sunrise_sunset(jd, lat, lon, tz_name, ctx=ctx)
        panch = compute_panchanga(jd, lat, lon, tz_name, ayanamsa=ayanamsa, sun_times=st, ctx=ctx, include_boundaries=False)

        score = 50
        reasons: List[str] = []
        if panch["nakshatra"]["name"] in auspicious_naks:
            score += 18
            reasons.append(f"Auspicious Nakshatra ({panch['nakshatra']['name']})")
        if panch["tithi"]["index"] not in rikta_tithis and panch["tithi"]["index"] != 30:
            score += 10
            reasons.append("Non-Rikta Tithi")
        else:
            score -= 18
            reasons.append("Rikta / Amavasya Tithi (generally avoided)")
        if panch["karana"]["is_bhadra"]:
            score -= 15
            reasons.append("Vishti (Bhadra) Karana active")
        if panch["calendar"]["is_panchaka"]:
            score -= 12
            reasons.append("Panchaka period active")
        if panch["vara"]["lord"] in ("Jupiter", "Venus", "Mercury", "Moon"):
            score += 8
            reasons.append(f"Benefic Vara ({panch['vara']['name']})")

        tara_label = None
        if natal_moon_nak_id is not None:
            cur_nak = panch["nakshatra"]["id"]
            ti = ((cur_nak - natal_moon_nak_id) % 27) % 9
            tara_label = TARA_NAMES[ti][0]
            if ti in (1, 3, 5, 7, 8):
                score += 12
                reasons.append(f"Favorable Tara Bala ({tara_label})")
            elif ti in (2, 4, 6):
                score -= 14
                reasons.append(f"Challenging Tara Bala ({tara_label})")

        chandra_ok = None
        if natal_moon_sign_id is not None:
            t_moon = calc_all_planets(jd, ayanamsa=ayanamsa, ctx=ctx)["Moon"]
            ch_h = ((t_moon["sign_id"] - natal_moon_sign_id) % 12) + 1
            chandra_ok = ch_h not in (6, 8, 12)
            score += 8 if chandra_ok else -10
            reasons.append(f"Chandra Bala H{ch_h} ({'OK' if chandra_ok else 'Avoid'})")

        score = max(0, min(100, score))
        results.append({
            "date": dt_local.strftime("%Y-%m-%d"),
            "weekday": panch["vara"]["english"],
            "vara": panch["vara"]["name"],
            "tithi": f"{panch['tithi']['name']} ({panch['tithi']['paksha'].split()[0]})",
            "nakshatra": panch["nakshatra"]["name"],
            "yoga": panch["yoga"]["name"],
            "karana": panch["karana"]["name"],
            "rahu_kaal": panch["muhurta_windows"]["rahu_kaal"],
            "abhijit_muhurta": panch["muhurta_windows"]["abhijit_muhurta"],
            "is_panchaka": panch["calendar"]["is_panchaka"],
            "tara_bala": tara_label,
            "chandra_bala_ok": chandra_ok,
            "score": score,
            "rating": "Excellent" if score >= 80 else "Good" if score >= 65 else "Fair" if score >= 45 else "Caution",
            "reasons": reasons,
        })

    return {"days": results, "note": "Daily snapshot evaluated at 10:00 AM local time; verify exact Tithi/Nakshatra boundary times before finalizing an event."}
