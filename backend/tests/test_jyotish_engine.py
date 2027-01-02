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


def test_demo_chart_exact_audit_values():
    """Verify every audited Demo Chart metric displayed on the Overview dashboard."""
    chart = _sample_delhi_chart(ref_date_iso="2027-01-02")
    assert chart["houses"]["ascendant"]["sign"] == "Cancer"
    assert chart["planets"]["Moon"]["sign"] == "Sagittarius"
    assert chart["ashtakavarga"]["sav_total"] == 337

    sb = chart["shadbala"]["shadbala"]
    assert sb["Saturn"]["total_rupas"] == pytest.approx(7.84, abs=0.02)
    assert sb["Saturn"]["ratio"] == pytest.approx(1.57, abs=0.02)
    assert sb["Mercury"]["total_rupas"] == pytest.approx(8.56, abs=0.02)
    assert sb["Mercury"]["ratio"] == pytest.approx(1.22, abs=0.02)
    assert sb["Mercury"]["is_strong"] is True

    # Mercury must NOT be mislabeled as "Pace Mercury Themes" when ratio >= 1.0
    titles = " ".join(x["title"] for x in chart["insights"]["executive_summary"])
    assert "Pace Mercury Themes" not in titles
    assert "Your strongest planet: Saturn" in titles

    # Active Dasha on 2027-01-02
    act = chart["dashas"]["vimshottari"]["active"]
    assert act["mahadasha"] == "Rahu"
    assert act["antardasha"] == "Sun"
    assert act["pratyantardasha"] == "Saturn"

    # Today's Weather 2027-01-02 (exact /8.0 BAV normalization)
    from jyotish.daily_weather import compute_daily_weather
    dw = compute_daily_weather(chart, "2027-01-02", 28.6139, 77.2090, "Asia/Kolkata")
    assert dw["daily_score"] == 82
    assert "out of 8" in dw["formula_note"]
    abhijit = next(b for b in dw["muhurta_blocks"] if "Abhijit" in b["label"])
    assert abhijit["start"] == "12:04" and abhijit["end"] == "12:45"

    # Shrapit source honesty note (later compilation, not BPHS)
    shrapit = [d for d in chart["yogas"]["doshas"] if "Shrapit" in d["name"]]
    if shrapit:
        assert "not" in shrapit[0]["source"].lower() or "later" in shrapit[0]["source"].lower()


def test_geocoding_hybrid_cache_and_utc_offset(monkeypatch):
    from jyotish import geocoding

    geocoding.clear_geocoding_cache()
    assert geocoding.utc_offset_label("Asia/Kolkata", "1990-05-15") == "UTC+05:30"
    assert geocoding.utc_offset_label("America/New_York", "2024-07-01") == "UTC-04:00"
    assert geocoding.utc_offset_label("America/New_York", "2024-01-15") == "UTC-05:00"

    # Offline fallback always resolves known cities
    off = client.get("/api/geocode?q=varanasi&online=false")
    assert off.status_code == 200
    assert any("Varanasi" in x["name"] for x in off.json()["locations"])

    # Mocked OpenStreetMap Nominatim lookup for a small town/village + caching check
    calls = {"n": 0}
    def fake_fetch(q, limit=8):
        calls["n"] += 1
        return ([{
            "name": "Haldwani",
            "display_name": "Haldwani, Nainital, Uttarakhand, India",
            "lat": "29.2183",
            "lon": "79.5130",
            "type": "town",
            "address": {"town": "Haldwani", "state_district": "Nainital", "state": "Uttarakhand", "country": "India"},
        }], None)

    monkeypatch.setattr(geocoding, "_fetch_nominatim", fake_fetch)
    r1 = client.get("/api/geocode?q=haldwani&online=true&date_iso=2004-01-14")
    r2 = client.get("/api/geocode?q=haldwani&online=true&date_iso=2004-01-14")
    assert r1.status_code == 200 and r2.status_code == 200
    assert any(x["name"] == "Haldwani" and x["tz"] == "Asia/Kolkata" and x["utc_offset"] == "UTC+05:30" for x in r1.json()["locations"])
    assert calls["n"] == 1, "Second identical geocode query should hit cache"


def test_openrouter_models_key_masking_and_mocked_responses(monkeypatch):
    import asyncio
    from jyotish import openrouter
    from jyotish.security import mask_api_key

    assert mask_api_key("sk-or-v1-1234567890abcdef") == "sk-or-…cdef"
    assert "1234567890" not in mask_api_key("sk-or-v1-1234567890abcdef")
    assert mask_api_key("") == ""

    models_r = client.get("/api/ai/models?provider=openrouter&free_only=true")
    assert models_r.status_code == 200
    mr = models_r.json()
    assert mr["default_model"] == "openrouter/free"
    assert len(mr["models"]) >= 1
    assert all(m.get("is_free") is True for m in mr["models"])
    assert not any("lyria" in m["id"].lower() for m in mr["models"])

    # Verify custom OpenAI-compatible SSRF guard & <think> stripping
    with pytest.raises(ValueError, match="Blocked"):
        openrouter._validate_custom_base_url("http://169.254.169.254/latest/meta-data")
    with pytest.raises(ValueError, match="Private"):
        openrouter._validate_custom_base_url("http://10.0.0.5/v1")
    assert openrouter._validate_custom_base_url("https://api.groq.com/openai/v1/chat/completions") == "https://api.groq.com/openai/v1"
    assert openrouter._extract_openai_text({"choices": [{"message": {"content": "<think>internal</think>Grounded reply."}}]}) == "Grounded reply."

    # Verify POST /api/ai/models rejects unknown provider
    bad_p = client.post("/api/ai/models", json={"provider": "bogus"})
    assert bad_p.status_code == 400

    # Offline fallback produces 7 structured sections
    birth_json = {
        "name": "AI Test", "year": 1990, "month": 5, "day": 15,
        "hour": 10, "minute": 30, "lat": 28.6139, "lon": 77.2090, "tz_name": "Asia/Kolkata",
    }
    off_r = client.post("/api/ai/interpret", json={"birth": birth_json, "question": "Career path?", "provider": "openrouter"})
    assert off_r.status_code == 200
    off_d = off_r.json()
    assert off_d["mode"] == "offline_grounded_fallback"
    assert "### 1. Simple Explanation" in off_d["answer"]
    assert "### 7. Practical Takeaway" in off_d["answer"]

    # Mocked OpenRouter connectivity: 401 invalid key, 404 model missing, malformed JSON
    class _FakeResp:
        def __init__(self, status_code, payload):
            self.status_code = status_code
            self._payload = payload
        def json(self):
            return self._payload
        def raise_for_status(self):
            if self.status_code >= 400:
                import httpx
                req = httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions")
                raise httpx.HTTPStatusError("err", request=req, response=httpx.Response(self.status_code, request=req))

    class _FakeClient:
        resp = None
        def __init__(self, *a, **kw): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def post(self, *a, **kw): return self.__class__.resp

    monkeypatch.setattr(openrouter.httpx, "AsyncClient", _FakeClient)
    _FakeClient.resp = _FakeResp(401, {})
    r401 = asyncio.run(openrouter.test_provider_connection("openrouter", "sk-or-secret-9999"))
    assert r401["ok"] is False and "Authentication failed" in r401["error"]
    assert "sk-or-secret-9999" not in str(r401)

    _FakeClient.resp = _FakeResp(404, {})
    r404 = asyncio.run(openrouter.test_provider_connection("openrouter", "sk-or-secret-9999", model="bad/model"))
    assert r404["ok"] is False and "not found" in r404["error"].lower()

    _FakeClient.resp = _FakeResp(200, {"choices": []})
    with pytest.raises(ValueError, match="Malformed provider"):
        asyncio.run(openrouter.run_grounded_ai(_sample_delhi_chart(), "Career?", provider="openrouter", api_key="sk-or-test-1234"))


def test_pdf_csv_json_exports_all_modules_and_hindi():
    from jyotish.pdf_report import MODULE_TITLES

    birth = {
        "name": "Demo Report", "year": 1990, "month": 5, "day": 15,
        "hour": 10, "minute": 30, "lat": 28.6139, "lon": 77.2090, "tz_name": "Asia/Kolkata",
    }
    partner_b = {**birth, "name": "Partner B", "year": 1992, "month": 11, "day": 20, "hour": 14, "minute": 15}
    mods = client.get("/api/export/modules").json()["modules"]
    assert len(mods) == len(MODULE_TITLES)

    # Complete English PDF with partner B + AI history
    r_en = client.post("/api/export/pdf", json={
        "birth": birth, "module": "complete", "lang": "en", "depth": "balanced",
        "chart_style": "north", "partner_b": partner_b, "date_iso": "2027-01-02",
        "ai_history": [{"role": "user", "content": "Career?"}, {"role": "assistant", "content": "Saturn is strong.", "model": "test"}],
    })
    assert r_en.status_code == 200
    assert r_en.headers["content-type"] == "application/pdf"
    assert r_en.content.startswith(b"%PDF-") and len(r_en.content) > 25000

    # Complete Hindi Devanagari PDF
    r_hi = client.post("/api/export/pdf", json={"birth": birth, "module": "complete", "lang": "hi", "chart_style": "east"})
    assert r_hi.status_code == 200 and r_hi.content.startswith(b"%PDF-") and len(r_hi.content) > 25000

    # Sample individual module exports including South Indian style & unknown time
    for mod in ("birth_chart", "strength", "dashas", "yogas", "playbook", "glossary", "traditions", "kp", "jaimini"):
        rm = client.post("/api/export/pdf", json={"birth": birth, "module": mod, "chart_style": "south"})
        assert rm.status_code == 200 and rm.content.startswith(b"%PDF-"), f"PDF failed for {mod}"

    r_unk = client.post("/api/export/pdf", json={"birth": {**birth, "birth_time_known": False}, "module": "complete"})
    assert r_unk.status_code == 200 and r_unk.content.startswith(b"%PDF-")

    # CSV & JSON exports
    for ds in ("planets", "shadbala", "ashtakavarga", "dashas", "yogas"):
        rc = client.post("/api/export/csv", json={"birth": birth, "dataset": ds})
        assert rc.status_code == 200 and "text/csv" in rc.headers["content-type"] and len(rc.content) > 100
    rj = client.post("/api/export/json", json={"birth": birth})
    assert rj.status_code == 200 and rj.json()["schema"] == "jyotishveda.export.v2"


def test_security_headers_and_rate_limiter():
    from jyotish.security import rate_limiter

    r = client.get("/api/health")
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"
    assert r.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"

    rate_limiter.reset()
    try:
        for _ in range(15):
            ok = client.post("/api/ai/test", json={"provider": "openrouter", "api_key": ""})
            assert ok.status_code == 200
        blocked = client.post("/api/ai/test", json={"provider": "openrouter", "api_key": ""})
        assert blocked.status_code == 429
        assert "Retry-After" in blocked.headers
    finally:
        rate_limiter.reset()


def test_relationship_manglik_reconciliation_papa_and_directional_swap():
    """Verify Manglik/Bhanga reconciliation, exact Papa Samyam sums & directional bride_is swap."""
    a = _sample_delhi_chart(name="Pushpesh", year=2004, month=1, day=14, hour=7, minute=30)
    b = _sample_delhi_chart(name="Nishtha", year=2005, month=12, day=28, hour=13, minute=20)
    m_b = compute_compatibility(a, b, "Pushpesh", "Nishtha", bride_is="b")
    m_a = compute_compatibility(a, b, "Pushpesh", "Nishtha", bride_is="a")

    ds = m_b["dosha_summary"]
    ma, mb = ds["manglik_refs_a"], ds["manglik_refs_b"]
    # Never claim "one chart" when both have uncancelled active refs
    if ma["effective_active"] and mb["effective_active"]:
        assert ds["kuja_mutual_cancelled"] is True
        assert "Both" in ds["kuja_balance"]
    assert all(isinstance(r["passed"], bool) and r["rule"] for r in ma["bhanga_rules"])
    assert all(isinstance(r["passed"], bool) and r["rule"] for r in mb["bhanga_rules"])

    # Verify exact Papa Samyam weight math
    for ref in (ma, mb):
        assert sum(r["lagna_weight"] for r in ref["papa_rows"]) == pytest.approx(ref["papa_samyam_lagna"], abs=1e-6)
        assert sum(r["moon_weight"] for r in ref["papa_rows"]) == pytest.approx(ref["papa_samyam_moon"], abs=1e-6)
        assert sum(r["venus_weight"] for r in ref["papa_rows"]) == pytest.approx(ref["papa_samyam_venus"], abs=1e-6)
        assert round(ref["papa_samyam_lagna"] + ref["papa_samyam_moon"], 2) == ref["papa_samyam"]
        assert round(ref["papa_samyam"] + ref["papa_samyam_venus"], 2) == ref["papa_samyam_all3"]

    # Directional Bride/Groom role recorded & Vashya rule_diff_note when score == 1.0
    assert m_b["directional_roles"]["bride_is"] == "b"
    assert m_a["directional_roles"]["bride_is"] == "a"
    assert m_b["essential_poruthams_matched"] >= 0
    assert sum(1 for d in m_b["dashakoota"] if d["essential"]) == 5
    yoni = next(k for k in m_b["ashtakoota"] if k["koota"] == "Yoni")
    assert "Yoni" in yoni["a"] and "(M)" not in yoni["a"] and "(F)" not in yoni["a"]
    vashya = next(k for k in m_b["ashtakoota"] if k["koota"] == "Vashya")
    if vashya["score"] == 1.0:
        assert vashya.get("rule_diff_note")


def test_relationship_overlays_aspects_yogas_mutual_impact_and_lenses():
    import re
    from jyotish.relationship_engine import _overlay_copy
    from jyotish.synastry_qa import compute_synastry

    # Sun & Mercury in House 9 must NEVER produce identical copy
    _, sun_h9 = _overlay_copy("Sun", 9, "A", "B", "balanced", "romance")
    _, mer_h9 = _overlay_copy("Mercury", 9, "A", "B", "balanced", "romance")
    assert sun_h9 != mer_h9

    a = _sample_delhi_chart(name="A", year=2004, month=1, day=14, hour=7, minute=30)
    b = _sample_delhi_chart(name="B", year=2005, month=12, day=28, hour=13, minute=20)
    rom = compute_synastry(a, b, "A", "B", mode="romance", reading_depth="balanced")
    biz = compute_synastry(a, b, "A", "B", mode="business", reading_depth="plain")
    fri = compute_synastry(a, b, "A", "B", mode="friendship", reading_depth="scholar")

    # Exact 2-decimal orbs & never harmonious boilerplate on Square/Opposition
    for asp in rom["synastry_aspects"]:
        assert re.match(r"^\d+\.\d{2}°$", asp["orb_str"]), f"Bad orb format: {asp['orb_str']}"
        if "Square" in asp["aspect"] or "Opposition" in asp["aspect"]:
            assert asp["nature"] == "tension"
            assert "Natural ease" not in asp["meaning"]
            assert "Smooth conversation" not in asp["meaning"]

    assert len(rom["vedic_drishti"]) > 0
    assert len(rom["mutual_impact"]) == 6
    assert all(m["a_to_b"] and m["b_to_a"] and m["positive"] and m["watch_out"] for m in rom["mutual_impact"])
    assert len(rom["relationship_dimensions"]) == 6
    assert all(len(d["drivers"]) >= 1 for d in rom["relationship_dimensions"])
    assert rom["dasha_sync"]["available"] and len(rom["dasha_sync"]["timeline_5y"]) == 10
    assert rom["jaimini_mirror"]["available"] and rom["jaimini_mirror"]["ul_a_2nd"] is not None
    assert rom["d9_check"]["venus_a_dignity"] and rom["d9_check"]["jupiter_a_dignity"]
    assert rom["tara_bala"]["a_to_b"]["name"] and len(rom["composite_midpoints"]) == 7
    assert len(rom["conversation_starters"]) == 5
    assert all(isinstance(c, dict) and c["source"] for c in rom["conversation_starters"])

    # Non-romance lenses suppress marriage terms (Kuja Dosha, Yoni, D9 Venus)
    for non_rom in (biz, fri):
        joined_dims = " ".join(d["label"] + " " + d["note"] for d in non_rom["relationship_dimensions"])
        joined_sum = " ".join(non_rom["summary_cards"].values())
        for banned in ("Kuja Dosha", "Yoni", "D9 Venus", "7th house"):
            assert banned not in joined_dims, f"Found romance term '{banned}' in {non_rom['mode']} dimensions"
            assert banned not in joined_sum, f"Found romance term '{banned}' in {non_rom['mode']} summary cards"

    # Unknown birth time cleanly disables house/Lagna-dependent relationship blocks
    unk = _sample_delhi_chart(name="Unk", birth_time_known=False)
    su = compute_synastry(unk, b, "Unk", "B", mode="romance")
    assert su["house_overlays"]["b_in_a"] == []
    assert su["dosha_summary"]["manglik_refs_a"]["from_lagna_house"] is None
    assert su["d9_check"]["available"] is False
    assert su["jaimini_mirror"]["available"] is False
    assert su["dasha_sync"]["available"] is False


def test_relationship_pdf_scopes_and_styles():
    birth_a = {
        "name": "Pushpesh Pant", "year": 2004, "month": 1, "day": 14,
        "hour": 7, "minute": 30, "lat": 28.4089, "lon": 77.3178, "tz_name": "Asia/Kolkata",
    }
    birth_b = {
        "name": "Nishtha Mishra", "year": 2005, "month": 12, "day": 28,
        "hour": 13, "minute": 20, "lat": 28.6139, "lon": 77.2090, "tz_name": "Asia/Kolkata",
    }
    for mod, style in [("milan", "north"), ("synastry", "south"), ("relationship_dossier", "east")]:
        r = client.post("/api/export/pdf", json={
            "birth": birth_a, "partner_b": birth_b,
            "module": mod, "chart_style": style, "synastry_mode": "romance",
            "bride_is": "b", "depth": "balanced",
        })
        assert r.status_code == 200, f"{mod} PDF failed: {r.text}"
        assert r.headers["content-type"] == "application/pdf"
        assert r.content.startswith(b"%PDF-") and len(r.content) > 15000
        # Multi-page output check
        assert r.content.count(b"/Type /Page\n") + r.content.count(b"/Type /Page ") >= 2 or len(r.content) > 30000

    # Unknown birth time relationship dossier PDF must succeed cleanly
    ru = client.post("/api/export/pdf", json={
        "birth": {**birth_a, "birth_time_known": False}, "partner_b": birth_b,
        "module": "relationship_dossier", "chart_style": "north",
    })
    assert ru.status_code == 200 and ru.content.startswith(b"%PDF-")


def test_gender_ephemeris_invariance_auto_bride_and_karaka_focus():
    """Gender must NEVER alter ephemeris math, while auto-setting Bride/Groom & classical Karaka focus."""
    from jyotish.synastry_qa import answer_guided_question, compute_synastry

    c_u = _sample_delhi_chart(name="A", gender="unspecified")
    c_m = _sample_delhi_chart(name="A", gender="male")
    c_f = _sample_delhi_chart(name="A", gender="female")

    # 1. Astronomical calculations MUST stay bit-for-bit identical across genders
    for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        assert c_u["planets"][p]["longitude"] == c_m["planets"][p]["longitude"] == c_f["planets"][p]["longitude"]
    assert c_u["ashtakavarga"]["sav_total"] == c_m["ashtakavarga"]["sav_total"] == c_f["ashtakavarga"]["sav_total"] == 337
    assert c_u["houses"]["ascendant"]["longitude"] == c_m["houses"]["ascendant"]["longitude"] == c_f["houses"]["ascendant"]["longitude"]

    # 2. Stri Jataka / Purusha Jataka Karaka focus in grounded readings & Guided Q&A
    f_headings = " ".join(pt["heading"] for pt in c_f["interpretations"]["sections"][0]["points"])
    m_headings = " ".join(pt["heading"] for pt in c_m["interpretations"]["sections"][0]["points"])
    u_headings = " ".join(pt["heading"] for pt in c_u["interpretations"]["sections"][0]["points"])
    assert "Stri Jataka" in f_headings and "Jupiter" in f_headings
    assert "Purusha Jataka" in m_headings and "Venus" in m_headings
    assert "Stri Jataka" not in u_headings and "Purusha Jataka" not in u_headings
    assert "Stri Jataka" in answer_guided_question(c_f, "relationships")["answer_plain"]
    assert "Purusha Jataka" in answer_guided_question(c_m, "relationships")["answer_plain"]

    # 3. Auto Bride/Groom detection from Birth Details gender
    b_f = _sample_delhi_chart(name="Nishtha", year=2005, month=12, day=28, hour=13, minute=20, gender="female")
    b_m = _sample_delhi_chart(name="Pushpesh", year=2004, month=1, day=14, hour=7, minute=30, gender="male")

    syn_fm = compute_synastry(b_f, b_m, "Nishtha", "Pushpesh", bride_is=None)
    assert syn_fm["directional_roles"]["bride_is"] == "a"
    assert syn_fm["directional_roles"]["auto_detected"] is True
    assert syn_fm["jaimini_mirror"]["spouse_karaka_a"]["planet"] == "Jupiter"
    assert syn_fm["jaimini_mirror"]["spouse_karaka_b"]["planet"] == "Venus"

    syn_mf = compute_synastry(b_m, b_f, "Pushpesh", "Nishtha", bride_is=None)
    assert syn_mf["directional_roles"]["bride_is"] == "b"
    assert syn_mf["directional_roles"]["auto_detected"] is True

    # Manual override always wins over auto-detection
    syn_ovr = compute_synastry(b_m, b_f, "Pushpesh", "Nishtha", bride_is="a")
    assert syn_ovr["directional_roles"]["bride_is"] == "a"
    assert syn_ovr["directional_roles"]["auto_detected"] is False
    yoni = next(k for k in syn_mf["ashtakoota"] if k["koota"] == "Yoni")
    assert yoni.get("yoni_gender_note")


