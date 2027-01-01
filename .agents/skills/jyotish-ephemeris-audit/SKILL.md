---
name: jyotish-ephemeris-audit
description: >-
  Audits and verifies astronomical accuracy in JyotishVeda's Swiss Ephemeris 3
  (pyswisseph3 DE441) engine. Use whenever modifying ephemeris.py, panchanga.py,
  vargas.py, parashari.py, cities.py, or debugging sunrise/sunset, ayanamsa,
  retrograde, combustion, Ashtakavarga, DST, or high-latitude calculations.
---

# Jyotish Ephemeris Audit

Run this procedure after any change to astronomical calculations or reference tables.

## Known `pyswisseph3` (Swiss Ephemeris 3) Pitfalls

1. **`get_ayanamsa_ex_ut()` tuple order:** Returns `(retflag, ayanamsa_deg)` — the ayanamsa is index `1`, NOT index `0`.
2. **`houses_ex()` 1-based indexing:** Returns 13 elements where `cusps[1]` is House 1 (`cusps[0]` is `0.0`). Always normalize via `_unpack_houses_result()`.
3. **Apparent topocentric sunrise/sunset:** Do **NOT** pass `SE_BIT_DISC_CENTER | SE_BIT_NO_REFRACTION` to `rise_trans()`. Default flags compute upper solar limb + atmospheric refraction (`-0.833°`) using city elevation from `cities.get_city_elevation(lat, lon)`.
4. **Mean Node retrograde badge:** Mean Rahu/Ketu always regress uniformly by definition; keep `show_retro_badge = False` on Mean Nodes and evaluate `speed_lon < 0` strictly for classical planets and True Nodes.
5. **Thread safety:** Always create an isolated `swe.Context()` per ayanamsa configuration via `make_context(ayanamsa)` instead of mutating module-level sidereal state.

## Required Mathematical Invariants

See [references/benchmarks.md](./references/benchmarks.md) for reference epochs and exact BPHS totals.

- **Ketu opposition:** `abs(((Ketu - Rahu) % 360) - 180) < 1e-3°`.
- **Sarvashtakavarga (SAV):** Sum across all 12 signs **must equal 337** on every chart.
- **Individual BAV totals:** Sun `48`, Moon `49`, Mars `39`, Mercury `54`, Jupiter `56`, Venus `52`, Saturn `39`, Ascendant `49`.
- **Classical combustion orbs:** Moon `12°`, Mars `17°`, Mercury `14°` direct / `12°` retro, Jupiter `11°`, Venus `10°` direct / `8°` retro, Saturn `15°`.
- **Unknown birth time guard:** When `birth_time_known=False`, `houses`, `vargas`, `shadbala`, `ashtakavarga`, `jaimini`, `kp`, `lal_kitab`, `dashas` (empty dict), and `playbook["available"]` (`False`) must never fabricate a noon chart.

## Verification Steps

1. Run the standalone audit helper:
   `backend\.venv\Scripts\python.exe .agents\skills\jyotish-ephemeris-audit\scripts\audit_chart.py`
2. Run the full test suite:
   `Set-Location backend; .\.venv\Scripts\pytest.exe -v`
3. Confirm every item in `chart["audit"]["checks"]` reports `passed: True` and check `audit["ephemeris_version"]`, `lst_hms`, `delta_t_seconds`, and `ayanamsa_with_nutation_dms`.
