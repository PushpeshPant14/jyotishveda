---
name: dasha-orrery-sync
description: >-
  Keeps Vimshottari Dashas, the Cosmic Orrery, Life-Timeline Intensity Wave,
  Overview Current Chapter, and Remedies & Playbook perfectly synchronized on
  exact calendar dates. Use when editing dasha.ts, CosmicOrrery.tsx,
  LifeTimelineChart.tsx, DashasTab.tsx, OverviewTab.tsx, or PlaybookTab.tsx.
---

# Dasha & Cosmic Orrery Synchronization

## Single Source of Truth

**NEVER** compute active MD/AD/PD independently inside a component, **NEVER** match only by calendar year (`p.year >= selYear` caused the historical `Rahu–Mercury` vs. `Rahu–Saturn` mismatch on pre-birthday dates!), and **NEVER** display stale `chart.dashas.vimshottari.active` when `selectedDate` differs.

- **Always call:** `getActiveDasha(chart, selectedDate)` from `frontend/src/utils/dasha.ts`.
- **Default date:** Always initialize with `getTodayIso()` (local browser date `new Date()`), never a hardcoded year string.

## Orrery & Timeline Integration Rules

1. **Orrery SVG padding:** Keep the outer container `aspectRatio: "1 / 1"`, generous `padding: 12`, and SVG `viewBox="-16 -16 552 552"` so the 12-sign Zodiac + 27-Nakshatra outer rim never clips at any viewport size.
2. **Smooth 60fps transit animation:** Fetch rotating transit longitudes from lightweight `POST /api/ephemeris_positions` (cached in `useRef<Map>`), NOT from the heavy `POST /api/chart` endpoint.
3. **Timeline Event Pins:** Persist per-chart life-event pins in `localStorage` keyed by `name + DOB`; fetch retrospective MD/AD/PD, Jupiter/Saturn transits, and Muntha via `POST /api/event_context`.
4. **Playbook Sync:** When `activeDasha` differs from `chart.playbook.active_period`, re-sync dynamically via `POST /api/playbook?md=...&ad=...&pd=...`.
5. **Cross-chart Highlighting:** Share `highlightedPlanet` / `onHighlightPlanet` from `App.tsx` across `OverviewTab`, `VedicChartSvg` (D1/D9), `DashasTab`, and `CosmicOrrery`.
