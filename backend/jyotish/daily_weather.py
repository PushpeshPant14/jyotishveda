"""Today's Personal Cosmic Weather, Smart Muhurta Windows, and Slow-Transit Tracker."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from zoneinfo import ZoneInfo

from .cities import get_city_elevation
from .constants import PLANET_META, SIGN_NAMES, TARA_NAMES
from .ephemeris import calc_all_planets, calc_planet_sidereal, calc_sunrise_sunset, jd_to_utc, local_to_utc, make_context, utc_to_jd
from .panchanga import compute_panchanga


def _find_sign_ingress_date(jd_start: float, planet: str, target_sign: int, direction: int, ayanamsa: str, node_mode: str, ctx: Any, max_days: int) -> Optional[str]:
    """Step & bisect to find exact entry (direction=-1) or exit (direction=+1) date for current sign."""
    step = 15.0 if planet == "Saturn" else (8.0 if planet == "Jupiter" else 12.0)
    prev_jd = jd_start
    cur_jd = jd_start
    elapsed = 0.0
    while elapsed < max_days:
        cur_jd += direction * step
        elapsed += step
        p = calc_planet_sidereal(cur_jd, planet, ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)
        if p["sign_id"] != target_sign:
            lo, hi = (prev_jd, cur_jd) if direction > 0 else (cur_jd, prev_jd)
            for _ in range(14):
                mid = (lo + hi) * 0.5
                mp = calc_planet_sidereal(mid, planet, ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)
                if (mp["sign_id"] == target_sign) == (direction > 0):
                    lo = mid
                else:
                    hi = mid
            return jd_to_utc(hi if direction > 0 else lo).strftime("%Y-%m-%d")
        prev_jd = cur_jd
    return None


def _build_muhurta_blocks(panch: Dict[str, Any], tz_name: str) -> List[Dict[str, Any]]:
    """Convert Panchanga Choghadiya + Abhijit + Rahu/Yamaganda/Gulika into chronological smart blocks."""
    tz = ZoneInfo(tz_name)
    mw = panch["muhurta_windows"]
    in_windows = [
        ("Rahu Kaal", mw["rahu_kaal"]["start_jd"], mw["rahu_kaal"]["end_jd"], "Avoid signing new agreements or major launches"),
        ("Yamaganda", mw["yamaganda"]["start_jd"], mw["yamaganda"]["end_jd"], "Best for routine maintenance, not fresh starts"),
        ("Gulika Kaal", mw["gulika_kaal"]["start_jd"], mw["gulika_kaal"]["end_jd"], "Use for careful cleanup or auditing existing work"),
    ]
    abh_s = mw["abhijit_muhurta"]["start"]
    abh_e = mw["abhijit_muhurta"]["end"]

    blocks: List[Dict[str, Any]] = []
    # Highlight Abhijit explicitly at top if not Wednesday
    blocks.append({
        "label": "Abhijit Muhurta",
        "start": abh_s[11:16] if abh_s else "—",
        "end": abh_e[11:16] if abh_e else "—",
        "start_iso": abh_s,
        "end_iso": abh_e,
        "tier": "Peak" if panch["vara"]["weekday_index"] != 3 else "Neutral",
        "use": "Best for important emails, interviews, pitches & launches" if panch["vara"]["weekday_index"] != 3 else "Midday window (caution on Wednesdays in some North Indian texts)",
    })

    for slot in panch["choghadiya"]["day"]:
        s_jd = slot["start_jd"]
        e_jd = slot["end_jd"]
        overlap_avoid = next((name for name, ws, we, _ in in_windows if not (e_jd <= ws or s_jd >= we)), None)
        name = slot["name"]
        if overlap_avoid:
            tier = "Avoid"
            advice = next(adv for n, _, _, adv in in_windows if n == overlap_avoid)
            lbl = f"{name} ({overlap_avoid} overlap)"
        elif name in ("Amrit", "Shubh", "Labh"):
            tier = "Peak"
            advice = (
                "Best for creative work, agreements & key calls" if name == "Amrit"
                else "Best for auspicious meetings, study & family decisions" if name == "Shubh"
                else "Best for financial reviews, outreach & negotiations"
            )
            lbl = f"{name} Choghadiya"
        elif name == "Char":
            tier = "Neutral"
            advice = "Best for travel, movement, flexible tasks & deep work"
            lbl = "Char Choghadiya"
        else:
            tier = "Avoid"
            advice = "Best for clearing backlog, admin & quiet deep work — avoid big commitments"
            lbl = f"{name} Choghadiya"

        blocks.append({
            "label": lbl,
            "start": slot["start"][11:16] if slot["start"] else "—",
            "end": slot["end"][11:16] if slot["end"] else "—",
            "start_iso": slot["start"],
            "end_iso": slot["end"],
            "tier": tier,
            "use": advice,
        })

    # Add explicit Rahu/Yama/Gulika entries as quick reference chips
    avoid_summary = [
        {"name": n, "start": jd_to_utc(ws).astimezone(tz).strftime("%H:%M"), "end": jd_to_utc(we).astimezone(tz).strftime("%H:%M"), "use": u}
        for n, ws, we, u in in_windows
    ]
    return {"blocks": blocks, "avoid_windows": avoid_summary}


def compute_daily_weather(
    chart: Dict[str, Any],
    date_iso: str,
    lat: float,
    lon: float,
    tz_name: str,
    ayanamsa: str = "lahiri",
    node_mode: str = "mean",
) -> Dict[str, Any]:
    """Compute Today's Personal Cosmic Weather (0-100), Smart Muhurtas, and Slow-Transit Tracker."""
    ctx = make_context(ayanamsa)
    y, m, d = [int(x) for x in date_iso[:10].split("-")]
    utc_dt, _ = local_to_utc(y, m, d, 9, 0, 0, tz_name)
    jd = utc_to_jd(utc_dt)
    elev = get_city_elevation(lat, lon)
    st = calc_sunrise_sunset(jd, lat, lon, tz_name, elev=elev, ctx=ctx)
    panch = compute_panchanga(jd, lat, lon, tz_name, ayanamsa=ayanamsa, sun_times=st, ctx=ctx, include_boundaries=True)
    t_planets = calc_all_planets(jd, ayanamsa=ayanamsa, node_mode=node_mode, ctx=ctx)

    natal_moon = chart["planets"]["Moon"]
    natal_asc_s = chart["houses"]["ascendant"]["sign_id"] if chart.get("houses") else None
    t_moon = t_planets["Moon"]

    # 1. Chandrabala (Moon transit house from natal Moon)
    ch_h = ((t_moon["sign_id"] - natal_moon["sign_id"]) % 12) + 1
    ch_scores = {1: 78, 2: 65, 3: 88, 4: 58, 5: 76, 6: 35, 7: 84, 8: 25, 9: 80, 10: 90, 11: 94, 12: 32}
    ch_score = ch_scores[ch_h]

    # 2. Tarabala (Nakshatra count from natal Moon Nakshatra mod 9)
    tara_idx = ((t_moon["nakshatra_id"] - natal_moon["nakshatra_id"]) % 27) % 9
    tara_name, tara_desc = TARA_NAMES[tara_idx]
    tara_scores = [58, 86, 36, 82, 34, 92, 28, 84, 94]
    tara_score = tara_scores[tara_idx]

    # 3. Moon Ashtakavarga BAV bindus in transit sign (0..8 -> exact percentage out of 8!)
    moon_bav = chart["ashtakavarga"]["bav"]["Moon"]["bindus"][t_moon["sign_id"]] if chart.get("ashtakavarga") else 4
    bav_score = max(0, min(100, round((moon_bav / 8.0) * 100)))

    # 4. Active Pratyantardasha lord Shadbala bonus
    pd_lord = None
    pd_score = 62
    mds = (chart.get("dashas") or {}).get("vimshottari", {}).get("mahadashas", [])
    for md in mds:
        if md["start"] <= date_iso < md["end"]:
            for ad in md.get("antardashas", []):
                if ad["start"] <= date_iso < ad["end"]:
                    pd_lord = ad["lord"]
                    for pd in ad.get("pratyantardashas", []):
                        if pd["start"] <= date_iso < pd["end"]:
                            pd_lord = pd["lord"]
                            break
                    break
            break
    sb = ((chart.get("shadbala") or {}).get("shadbala") or {}).get(pd_lord) if pd_lord else None
    if sb:
        pd_score = max(28, min(96, round(sb["ratio"] * 68)))

    daily_score = round(ch_score * 0.30 + tara_score * 0.30 + bav_score * 0.20 + pd_score * 0.20)
    tier = "High Flow" if daily_score >= 76 else "Supportive" if daily_score >= 60 else "Steady / Balanced" if daily_score >= 46 else "Go Gently"

    # Slow-Moving Transits with exact entry/exit ingress dates!
    slow_specs = [
        ("Saturn", 1100, "Long-term karma, structure & accountability"),
        ("Jupiter", 480, "Growth, wisdom, opportunity & expansion"),
        ("Rahu", 650, "Ambition, novelty, foreign & digital pull"),
        ("Ketu", 650, "Refinement, letting go & inner focus"),
    ]
    slow_transits: List[Dict[str, Any]] = []
    for p_name, max_d, theme in slow_specs:
        tp = t_planets[p_name]
        s_id = tp["sign_id"]
        entry = _find_sign_ingress_date(jd, p_name, s_id, -1, ayanamsa, node_mode, ctx, max_d)
        exit_d = _find_sign_ingress_date(jd, p_name, s_id, +1, ayanamsa, node_mode, ctx, max_d)
        prog_pct = round((tp["degree"] / 30.0) * 100.0, 1)
        if entry and exit_d:
            try:
                e_dt = datetime.fromisoformat(entry)
                x_dt = datetime.fromisoformat(exit_d)
                c_dt = datetime(y, m, d)
                span = max(1, (x_dt - e_dt).days)
                prog_pct = round(max(0.0, min(100.0, ((c_dt - e_dt).days / span) * 100.0)), 1)
            except Exception:
                pass
        h_moon = ((s_id - natal_moon["sign_id"]) % 12) + 1
        h_lagna = ((s_id - natal_asc_s) % 12) + 1 if natal_asc_s is not None else None
        badge = None
        if p_name == "Saturn":
            if h_moon in (12, 1, 2):
                badge = f"Sade Sati ({'Rising' if h_moon == 12 else 'Peak' if h_moon == 1 else 'Setting'})"
            elif h_moon in (4, 8):
                badge = f"Dhaiya / Kantaka Shani (H{h_moon} from Moon)"
        slow_transits.append({
            "planet": p_name,
            "sign": tp["sign"],
            "dms": tp["dms"],
            "is_rx": tp["show_retro_badge"],
            "house_from_lagna": h_lagna,
            "house_from_moon": h_moon,
            "entry_date": entry,
            "exit_date": exit_d,
            "progress_pct": prog_pct,
            "special_badge": badge,
            "theme": theme,
        })

    muhurta = _build_muhurta_blocks(panch, tz_name)

    return {
        "date_iso": date_iso[:10],
        "daily_score": daily_score,
        "rating": tier,
        "headline": (
            "Strong green light for visible outreach, key decisions, and momentum." if daily_score >= 76
            else "Supportive day — steady progress on priority commitments." if daily_score >= 60
            else "Balanced rhythm — ideal for planning, routine tasks, and careful review." if daily_score >= 46
            else "Reflective, lower-bandwidth day — protect rest, simplify, and avoid impulsive bets."
        ),
        "basis": f"Moon in {t_moon['sign']} ({t_moon['nakshatra']}) · Chandrabala H{ch_h} · {tara_name} Tara · Moon BAV {moon_bav}/8" + (f" · PD {pd_lord}" if pd_lord else ""),
        "formula_note": "Weighted score: 30% Chandrabala + 30% Tarabala + 20% Moon BAV (out of 8) + 20% Active PD Shadbala.",
        "factors": [
            {"label": f"Chandrabala (H{ch_h} from Moon)", "score": ch_score, "detail": f"Transit Moon in {t_moon['sign']}"},
            {"label": f"Tarabala ({tara_name})", "score": tara_score, "detail": tara_desc},
            {"label": f"Moon Transit BAV ({moon_bav}/8 bindus)", "score": bav_score, "detail": f"Ashtakavarga support in {t_moon['sign']} (avg ~4/8; 20% weight)"},
            {"label": f"Active PD ({pd_lord or '—'})", "score": pd_score, "detail": "Pratyantardasha baseline stamina"},
        ],
        "panchanga_mini": {
            "tithi": f"{panch['tithi']['name']} ({panch['tithi']['paksha'].split()[0]})",
            "nakshatra": f"{panch['nakshatra']['name']} P{panch['nakshatra']['pada']}",
            "vara": panch["vara"]["name"],
            "yoga": panch["yoga"]["name"],
            "sunrise": panch["sun_times"]["sunrise"][11:16] if panch["sun_times"]["sunrise"] else "—",
            "sunset": panch["sun_times"]["sunset"][11:16] if panch["sun_times"]["sunset"] else "—",
        },
        "muhurta_blocks": muhurta["blocks"],
        "avoid_windows": muhurta["avoid_windows"],
        "slow_transits": slow_transits,
    }
