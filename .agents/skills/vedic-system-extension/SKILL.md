---
name: vedic-system-extension
description: >-
  Guides adding new ancient Vedic astrology systems, divisional charts (Vargas),
  Dashas, Yogas/Doshas, or FastAPI endpoints to JyotishVeda. Use when extending
  Parashari, Jaimini, KP, Bhrigu Nadi, Tajika, Lal Kitab, Muhurta, or Synastry.
---

# Extending JyotishVeda with New Vedic Systems

Follow this strict sequence so every new calculation remains deterministic,
source-cited, and cleanly separated from other traditions.

## Rules

1. **Zero LLM math:** All positions, houses, Dashas, aspects, scores, and timings belong in pure Python modules under `backend/jyotish/`, never in prompts or React JSX.
2. **Thread-safe ephemeris:** Call `make_context(ayanamsa)` from `jyotish.ephemeris` (do not use global `swe.set_sid_mode`).
3. **Label traditions clearly:** Never mix distinct schools (e.g., Lal Kitab fixed houses, KP Placidus cusps, Jaimini Rashi Drishti) into Parashari Whole Sign rules without an explicit `tradition_note`.
4. **Honesty guard for unknown birth time:** Check `if not birth_time_known:` inside `engine.py` and return `None` / `{"available": False}` for any Ascendant-, house-, cusp-, or Dasha-dependent feature.
5. **Source citations & cancellations:** Every Yoga, Dosha, or Koota must include `source` (classical text), exact computed `reason`, and classical cancellation (`Bhanga`) checks.
   - Note: `Yogakaraka` applies ONLY to a single planet owning both a non-Lagnesha Kendra (`4/7/10`) and a non-Lagnesha Trikona (`5/9`), never just House 1.

## Step-by-Step Integration

1. Implement the pure computation in `backend/jyotish/<module>.py` (returning JSON-serializable dicts with exact computed numbers).
2. Wire into `backend/jyotish/engine.py` (guarded by `birth_time_known` where needed) and expose a Pydantic-validated route in `backend/main.py` using absolute imports (`from jyotish...`).
3. Add a React view under `frontend/src/components/` supporting:
   - The global `ReadingDepth` prop (`plain | balanced | scholar`)
   - Expandable `Astrological Basis` pills
   - Registration inside `App.tsx` (`CORE_TABS` max 5 pills; put specialized modules in `ADV_TABS` under **`More Systems ▾`**)
   - Registration inside `CommandPalette.tsx` (`Ctrl+K` / `⌘K` items)
4. Add unit tests in `backend/tests/test_jyotish_engine.py` covering invariants, bounds, and `birth_time_known=False`.
5. Run `.agents/skills/jyotishveda-verify-ship/scripts/verify_all.ps1`.
