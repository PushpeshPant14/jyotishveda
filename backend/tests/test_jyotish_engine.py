"""Verification & mathematical invariant test suite for JyotishVeda."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from jyotish.engine import compute_full_chart
from jyotish.ephemeris import get_ayanamsa_ut, local_to_utc, make_context, utc_to_jd
from jyotish.matching import compute_compatibility
from jyotish.nadi_tajika_lalkitab import compute_varshaphala
from jyotish.transits_muhurta import compute_prashna, scan_muhurta
from main import app

client = TestClient(app)


def _sample_delhi_chart(**overrides):
    kwargs = dict(
        name="Reference Delhi 1990",
        year=1990, month=5, day=15, hour=10, minute=30, second=0,
        lat=28.6139, lon=77.2090, tz_name="Asia/Kolkata",
        location_label="New Delhi, India",
    )
    kwargs.update(overrides)
    return compute_full_chart(**kwargs)


def test_lahiri_ayanamsa_known_epoch():
    """Verify Lahiri ayanamsa for J2000 (2000-01-01 12:00 UT) is ~23°51'25\" (~23.857°)."""
    utc_dt, _ = local_to_utc(2000, 1, 1, 12, 0, 0, "UTC")
    jd = utc_to_jd(utc_dt)
    ayan = get_ayanamsa_ut(jd, "lahiri", make_context("lahiri"))
    assert 23.84 < ayan < 23.87, f"Unexpected J2000 Lahiri ayanamsa: {ayan}"


def test_ashtakavarga_exact_sav_337_invariant():
    """Mathematical BPHS invariant: SAV MUST equal 337 across ANY birth chart."""
    for yr, lat, lon, tz in [
        (1990, 28.6139, 77.2090, "Asia/Kolkata"),
        (1985, 13.0827, 80.2707, "Asia/Kolkata"),
        (2001, 40.7128, -74.0060, "America/New_York"),
        (1972, 51.5074, -0.1278, "Europe/London"),
    ]:
        chart = compute_full_chart(
            year=yr, month=8, day=15, hour=6, minute=45, lat=lat, lon=lon, tz_name=tz
        )
        av = chart["ashtakavarga"]
        assert av["sav_total"] == 337, f"SAV invariant violated: {av['sav_total']}"
        assert av["bav"]["Sun"]["total"] == 48
        assert av["bav"]["Moon"]["total"] == 49
        assert av["bav"]["Mars"]["total"] == 39
        assert av["bav"]["Mercury"]["total"] == 54
        assert av["bav"]["Jupiter"]["total"] == 56
        assert av["bav"]["Venus"]["total"] == 52
        assert av["bav"]["Saturn"]["total"] == 39
        assert av["bav"]["Ascendant"]["total"] == 49


def test_shodashvarga_all_16_charts_present():
    chart = _sample_delhi_chart()
    vargas = chart["vargas"]["vargas"]
    expected = {"D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12", "D16", "D20", "D24", "D27", "D30", "D40", "D45", "D60"}
    assert set(vargas.keys()) == expected
    for vid, vdata in vargas.items():
        assert "Ascendant" in vdata["placements"]
        for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
            assert 0 <= vdata["placements"][p]["sign_id"] < 12


def test_unknown_birth_time_withholds_time_sensitive_sections():
    chart = _sample_delhi_chart(birth_time_known=False)
    assert chart["houses"] is None
    assert chart["vargas"] is None
    assert chart["shadbala"] is None
    assert chart["ashtakavarga"] is None
    assert chart["jaimini"] is None
    assert chart["kp"] is None
    assert chart["lal_kitab"] is None
    assert chart["dashas"] == {}
    assert any("UNKNOWN" in w for w in chart["meta"]["warnings"])


def test_rahu_ketu_exact_180_separation():
    for mode in ("mean", "true"):
        chart = _sample_delhi_chart(node_mode=mode)
        r = chart["planets"]["Rahu"]["longitude"]
        k = chart["planets"]["Ketu"]["longitude"]
        sep = abs(((k - r) % 360.0) - 180.0)
        assert sep < 1e-4, f"Rahu-Ketu not opposite ({mode}): {sep}"


def test_vimshottari_120_year_sum_and_active_period():
    chart = _sample_delhi_chart(ref_date_iso="2027-01-01")
    vim = chart["dashas"]["vimshottari"]
    total = sum(m["full_years"] for m in vim["mahadashas"])
    assert abs(total - 120.0) < 1e-6
    assert vim["active"]["mahadasha"] is not None
    assert vim["active"]["antardasha"] is not None


def test_varshaphala_solar_return_sub_arcsecond_precision():
    base = _sample_delhi_chart()
    vf = compute_varshaphala(
        birth_jd=base["meta"]["jd_ut"],
        birth_asc_sign_id=base["houses"]["ascendant"]["sign_id"],
        birth_sun_lon=base["planets"]["Sun"]["longitude"],
        lat=28.6139, lon=77.2090, tz_name="Asia/Kolkata", target_year=2027,
    )
    assert vf["precision_arcsec"] < 0.05, f"Solar return error too large: {vf['precision_arcsec']}\""
    assert len(vf["mudda_dasha"]) == 9


def test_jaimini_kp_lalkitab_nadi_integrity():
    chart = _sample_delhi_chart()
    assert len(chart["jaimini"]["karakas_7"]) == 7
    assert len(chart["jaimini"]["karakas_8"]) == 8
    assert len(chart["jaimini"]["arudha_padas"]) == 12
    assert len(chart["kp"]["cusps"]) == 12
    assert len(chart["kp"]["house_significators"]) == 12
    assert len(chart["bhrigu_nadi"]["trine_groups"]) == 4
    assert len(chart["lal_kitab"]["planets"]) == 9


def test_compatibility_ashtakoota_bounds():
    a = _sample_delhi_chart(year=1990, month=5, day=15)
    b = _sample_delhi_chart(year=1992, month=11, day=20, hour=14, minute=15)
    m = compute_compatibility(a, b, "A", "B")
    assert 0 <= m["total_score"] <= 36
    assert len(m["ashtakoota"]) == 8
    assert len(m["dashakoota"]) == 10


def test_polar_latitude_fallback():
    chart = compute_full_chart(
        name="Arctic Test", year=2000, month=6, day=21, hour=12, minute=0,
        lat=70.0, lon=25.0, tz_name="Europe/Oslo", house_system="placidus",
    )
    assert chart["houses"]["system"] == "sripati"
    assert any("Placidus" in w for w in chart["meta"]["warnings"])


def test_dst_ambiguity_warning():
    # US DST fall-back ambiguous hour: 2023-11-05 01:30 America/New_York
    chart = compute_full_chart(
        year=2023, month=11, day=5, hour=1, minute=30,
        lat=40.7128, lon=-74.0060, tz_name="America/New_York",
    )
    assert any("Ambiguous DST" in w for w in chart["meta"]["warnings"])


def test_fastapi_endpoints():
    assert client.get("/api/health").status_code == 200
    assert len(client.get("/api/cities?q=varanasi").json()["cities"]) >= 1
    resp = client.post("/api/chart", json={
        "name": "API Test", "year": 1990, "month": 5, "day": 15,
        "hour": 10, "minute": 30, "lat": 28.6139, "lon": 77.2090, "tz_name": "Asia/Kolkata",
    })
    assert resp.status_code == 200
    assert resp.json()["ashtakavarga"]["sav_total"] == 337
    pr = client.post("/api/prashna", json={"lat": 28.6139, "lon": 77.2090, "query_house": 10, "question": "Career shift"})
    assert pr.status_code == 200
    mh = client.post("/api/muhurta", json={"start_date_iso": "2027-01-01", "days": 5, "lat": 28.6139, "lon": 77.2090})
    assert mh.status_code == 200
    assert len(mh.json()["days"]) == 5
    sens = client.post("/api/sensitivity", json={
        "name": "Sens Test", "year": 1990, "month": 5, "day": 15,
        "hour": 10, "minute": 30, "lat": 28.6139, "lon": 77.2090, "tz_name": "Asia/Kolkata",
    })
    assert sens.status_code == 200
    assert len(sens.json()["samples"]) == 11
    eph = client.post("/api/ephemeris_positions?date_iso=2027-01-01&ayanamsa=lahiri&node_mode=mean")
    assert eph.status_code == 200
    assert "Saturn" in eph.json()["planets"]


def test_delhi_1990_sunrise_sunset_benchmark():
    """Verify apparent topocentric sunrise (~05:31) & sunset (~19:04-19:05) IST on 15 May 1990, New Delhi."""
    chart = _sample_delhi_chart()
    sr = chart["panchanga"]["sun_times"]["sunrise"]
    ss = chart["panchanga"]["sun_times"]["sunset"]
    # Extract HH:MM
    sr_h, sr_m = [int(x) for x in sr[11:16].split(":")]
    ss_h, ss_m = [int(x) for x in ss[11:16].split(":")]
    sr_min = sr_h * 60 + sr_m
    ss_min = ss_h * 60 + ss_m
    assert abs(sr_min - (5 * 60 + 31)) <= 1, f"Expected sunrise ~05:31 IST, got {sr}"
    assert abs(ss_min - (19 * 60 + 4)) <= 1, f"Expected sunset ~19:04-19:05 IST, got {ss}"


def test_pre_sunrise_birth_inherits_previous_vara():
    """Birth at 04:30 IST on Tuesday 1990-05-15 (before 05:31 sunrise) must be Somavara (Monday)."""
    chart = _sample_delhi_chart(hour=4, minute=30)
    assert chart["panchanga"]["vara"]["name"] == "Somavara"


def test_mean_node_suppresses_redundant_retro_badge():
    c_mean = _sample_delhi_chart(node_mode="mean")
    assert c_mean["planets"]["Rahu"]["show_retro_badge"] is False
    assert c_mean["planets"]["Ketu"]["show_retro_badge"] is False
    assert c_mean["planets"]["Sun"]["show_retro_badge"] is False
    assert c_mean["planets"]["Moon"]["show_retro_badge"] is False
    # Check audit telemetry & insights
    assert len(c_mean["audit"]["checks"]) >= 6
    assert all(ch["passed"] for ch in c_mean["audit"]["checks"])
    assert len(c_mean["insights"]["executive_summary"]) == 4
    assert len(c_mean["insights"]["life_domains"]) == 5
    assert all(0 <= d["score"] <= 100 for d in c_mean["insights"]["life_domains"])
    assert len(c_mean["insights"]["timeline"]) >= 85


def test_combustion_orbs_and_shodashvarga_odd_even():
    from jyotish.constants import PLANET_META
    from jyotish.vargas import _varga_sign
    assert PLANET_META["Moon"]["combust_orb"] == 12.0
    assert PLANET_META["Mars"]["combust_orb"] == 17.0
    assert PLANET_META["Mercury"]["combust_orb"] == 14.0
    assert PLANET_META["Mercury"]["combust_orb_rx"] == 12.0
    assert PLANET_META["Jupiter"]["combust_orb"] == 11.0
    assert PLANET_META["Venus"]["combust_orb"] == 10.0
    assert PLANET_META["Venus"]["combust_orb_rx"] == 8.0
    assert PLANET_META["Saturn"]["combust_orb"] == 15.0
    # D2 odd sign (Aries 5°) -> Leo(4); even sign (Taurus 5°) -> Cancer(3)
    assert _varga_sign(5.0, "D2", "parashari")[0] == 4
    assert _varga_sign(35.0, "D2", "parashari")[0] == 3
    # D9: Aries 0° -> Aries(0); Taurus 0° -> Capricorn(9); Gemini 0° -> Libra(6); Cancer 0° -> Cancer(3)
    assert _varga_sign(0.1, "D9")[0] == 0
    assert _varga_sign(30.1, "D9")[0] == 9
    assert _varga_sign(60.1, "D9")[0] == 6
    assert _varga_sign(90.1, "D9")[0] == 3
    # D10: odd starts from same sign; even starts from 9th
    assert _varga_sign(1.0, "D10")[0] == 0
    assert _varga_sign(31.0, "D10")[0] == (1 + 8) % 12
    # D3: 0-10 same, 10-20 5th, 20-30 9th
    assert _varga_sign(15.0, "D3")[0] == 4
    assert _varga_sign(25.0, "D3")[0] == 8


def test_playbook_all_7_sections_dynamic():
    chart = _sample_delhi_chart(ref_date_iso="2027-01-01")
    pb = chart["playbook"]
    assert pb["available"] is True
    assert len(pb["remedies"]) >= 2
    assert len(pb["gemstone_matrix"]) == 9
    assert len(pb["dos"]) >= 5
    assert len(pb["donts"]) >= 5
    assert 0 <= pb["wealth"]["score"] <= 100
    assert len(pb["wealth"]["channels"]) >= 1
    assert len(pb["wealth"]["prosperity_windows"]) >= 1
    assert pb["excel"]["unfair_advantage"]
    assert len(pb["teaser_top_3"]) == 3
    # Unknown birth time guard
    unk = _sample_delhi_chart(birth_time_known=False)
    assert unk["playbook"]["available"] is False


def test_daily_weather_synastry_guided_and_event_context():
    birth = dict(
        name="A", year=1990, month=5, day=15, hour=10, minute=30,
        lat=28.6139, lon=77.2090, tz_name="Asia/Kolkata",
    )
    b2 = dict(
        name="B", year=1992, month=11, day=20, hour=14, minute=15,
        lat=19.0760, lon=72.8777, tz_name="Asia/Kolkata",
    )
    dw = client.post("/api/daily_weather", json={"birth": birth, "date_iso": "2027-01-01"})
    assert dw.status_code == 200
    dwd = dw.json()
    assert 0 <= dwd["daily_score"] <= 100
    assert len(dwd["muhurta_blocks"]) >= 8
    assert len(dwd["slow_transits"]) == 4

    syn = client.post("/api/synastry", json={"partner_a": birth, "partner_b": b2, "mode": "business"})
    assert syn.status_code == 200
    sd = syn.json()
    assert sd["mode"] == "business"
    assert 0 <= sd["total_score"] <= 36
    assert "summary_cards" in sd and "overlay_planets" in sd

    qa = client.post("/api/ask_guided", json={"birth": birth, "question_id": "career_leap"})
    assert qa.status_code == 200
    assert qa.json()["headline"] and len(qa.json()["basis"]) >= 2

    ev = client.post("/api/event_context", json={"birth": birth, "event_date_iso": "2020-06-15"})
    assert ev.status_code == 200
    assert ev.json()["muntha_sign"] and ev.json()["jupiter"]["sign"] and ev.json()["saturn"]["sign"]

    # Check Varshaphala Opportunity & Caution Mudda tags
    vf = client.post("/api/varshaphala", json={"birth": birth, "target_year": 2027}).json()
    tags = [m["tag"] for m in vf["mudda_dasha"]]
    assert tags.count("Opportunity") == 3
    assert tags.count("Caution") == 2


def test_match_and_synastry_unknown_birth_time_no_crash():
    client = TestClient(app)
    known = {
        "name": "Known",
        "year": 1990, "month": 5, "day": 15, "hour": 10, "minute": 30, "second": 0,
        "lat": 28.6139, "lon": 77.209, "tz_name": "Asia/Kolkata", "birth_time_known": True,
    }
    unknown = {**known, "name": "Unknown", "birth_time_known": False}
    m = client.post("/api/match", json={"partner_a": known, "partner_b": unknown})
    assert m.status_code == 200
    assert 0 <= m.json()["total_score"] <= 36

    s = client.post("/api/synastry", json={"partner_a": unknown, "partner_b": known, "mode": "romance"})
    assert s.status_code == 200
    assert s.json()["d9_check"]["available"] is False


def test_production_spa_fallback_and_path_traversal_guard(tmp_path, monkeypatch):
    import importlib
    import main as main_mod

    static_dir = tmp_path / "static"
    static_dir.mkdir()
    (static_dir / "index.html").write_text("<html><body>JyotishVeda SPA</body></html>", encoding="utf-8")
    monkeypatch.setenv("STATIC_DIR", str(static_dir))
    reloaded = importlib.reload(main_mod)
    try:
        client = TestClient(reloaded.app)
        # Root & deep SPA routes serve index.html
        assert client.get("/").status_code == 200
        assert "JyotishVeda SPA" in client.get("/some/client/route").text
        # Unknown API route returns 404 JSON, never HTML
        r_api = client.get("/api/does_not_exist")
        assert r_api.status_code == 404
        assert "JyotishVeda SPA" not in r_api.text
        # Path traversal attempt must not expose main.py
        r_trav = client.get("/../main.py")
        assert "FastAPI" not in r_trav.text
    finally:
        monkeypatch.delenv("STATIC_DIR", raising=False)
        importlib.reload(main_mod)
