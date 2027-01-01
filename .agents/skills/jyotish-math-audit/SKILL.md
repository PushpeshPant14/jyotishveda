---
name: jyotish-math-audit
description: >-
  Audits and verifies Vedic astrology calculations (DE441 ephemeris, Lahiri
  Ayanamsa, single-source-of-truth Vimshottari Dasha sync across
  Overview/Orrery/Timeline, Ketu = (Rahu + 180) % 360, SAV total = exactly 337,
  topocentric sunrise/sunset with -0.833° refraction, exact retrograde and
  combustion rules, and historical IANA timezones).
---

# Jyotish Math Audit

Use this skill after **every** mathematical, astronomical, ephemeris, Dasha,
Ashtakavarga, Shodashvarga, or Panchanga change in **JyotishVeda**.

## Required Astronomical & Mathematical Checks

1. **DE441 Ephemeris & Ayanamsa:**
   - Verify calculations use Swiss Ephemeris 3 (DE441 built-in via `pyswisseph3`) through thread-safe `swe.Context()` (`make_context(ayanamsa)`).
   - Remember `pyswisseph3`'s `get_ayanamsa_ex_ut()` returns `(retflag, ayanamsa_deg)` — read index `1`.
   - Confirm J2000 (`2000-01-01 12:00 UTC`) Lahiri Ayanamsa is `~23.857°` (`23.84° < ayan < 23.87°`).
2. **Single-Source-of-Truth Vimshottari Dasha Sync:**
   - Overview *Current Chapter*, the **Cosmic Orrery**, the **Life-Timeline Intensity Wave**, `DashasTab`, and `PlaybookTab` must all resolve active `MD / AD / PD` from the exact same `getActiveDasha(chart, selectedDate)` function in `frontend/src/utils/dasha.ts` using exact `YYYY-MM-DD` comparison (never calendar-year-only matching).
   - Default to `getTodayIso()` (user's local date).
3. **Exact Nodal Opposition:**
   - Always assert `Ketu == (Rahu + 180°) mod 360°` (error `< 1e-3°`) for both Mean and True nodes.
4. **Sarvashtakavarga (SAV) Invariant:**
   - Total SAV across all 12 signs must equal **exactly `337`** on every chart.
   - Verify exact BPHS individual BAV row sums: Sun `48`, Moon `49`, Mars `39`, Mercury `54`, Jupiter `56`, Venus `52`, Saturn `39`, Ascendant `49`.
5. **Topocentric Sunrise / Sunset (`-0.833°` refraction):**
   - Compute apparent upper-limb sunrise/sunset with `-0.833°` atmospheric refraction and city elevation (`cities.get_city_elevation(lat, lon)`), NOT `SE_BIT_DISC_CENTER | SE_BIT_NO_REFRACTION`.
   - Ensure pre-sunrise births inherit the previous Vedic weekday (`Vara`).
6. **Retrograde & Combustion Rules:**
   - Compute retrograde (`R`) strictly from daily geocentric longitudinal speed (`speed_lon < 0`). Suppress redundant `R` badges on Mean Nodes (`show_retro_badge = False`).
   - Enforce classical Sun combustion orbs: Moon `12°`, Mars `17°`, Mercury `14°` direct / `12°` retro, Jupiter `11°`, Venus `10°` direct / `8°` retro, Saturn `15°`.
7. **Historical IANA Timezones & Honesty Guards:**
   - Use `zoneinfo.ZoneInfo` + `timezonefinder` with explicit ambiguous DST fall-back warnings (`dst_fold`) and polar Placidus fallbacks.
   - When `birth_time_known=False`, withhold Ascendant, houses, Vargas (`D2–D60`), Shadbala, Ashtakavarga, Jaimini, KP, Lal Kitab, Dashas, and Playbook instead of fabricating a noon chart.

## Mandatory Test & Benchmark Verification

After every math change:

1. Run the project's unit test suite:
   - **Backend (this repo's primary math engine):**
     `Set-Location backend; .\.venv\Scripts\pytest.exe -v`
   - **Frontend (if TypeScript math/unit tests with `vitest` / `npm test` are added):**
     `Set-Location frontend; npm test`
2. Run the standalone audit helper:
   `backend\.venv\Scripts\python.exe .agents\skills\jyotish-ephemeris-audit\scripts\audit_chart.py`
3. Verify the **canonical benchmark chart** (`15 May 1990, 10:30 AM IST, New Delhi`, `28.6139°N, 77.2090°E, 216 m`):
   - **Sunrise:** `~05:31 IST` (reference: `05:30:48 IST`)
   - **Sunset:** `~19:05 IST` (reference: `19:04:27 IST`)
   - **SAV Total:** `337` (exact)
   - **Pre-sunrise Vara check:** `04:30 IST` on the same civil Tuesday must return `Somavara` (Monday).
   - **Lahiri Ayanamsa:** `~23°43'21"` (`23.7225°`, without nutation).
