# JyotishVeda Engineering Rules (`AGENTS.md`)

## Core Architecture & Design System
- **Single Brand Identity:** Preserve JyotishVeda's Solar Ivory / Dawn (`#f5f0e7` base, `#142243` navy ink, `#8c5605` brass gold) and Cosmic Obsidian (`#060912` base, `#e6c26e` brass gold) Liquid Glass design system. One cohesive system—never mix conflicting styles from multiple skills.
- **Typography:** `Fraunces` (display serif headings) + `Plus Jakarta Sans` (UI prose & non-slashed tabular lining numerals via `font-variant-numeric: tabular-nums lining-nums`). Enforce a **`12px` (`0.75rem`) hard font floor**.
- **Overlays & Pickers:** Every floating menu, popover, modal, drawer, calendar/time picker, and tooltip MUST render via `createPortal(..., document.body)` to escape `backdrop-filter` stacking contexts. Never use native `<input type="date">` or `<input type="time">`.
- **Accessibility & Motion:** Wrap `<App />` in `<MotionConfig reducedMotion="user">`, keep explicit CSS transitions (never `transition: all`), give icon-only buttons `aria-label`, and use semantic `<button>` elements for interactive controls.

## Astrology Accuracy & Honesty Standards
- **Zero LLM Math:** Every longitude, ayanamsa, house cusp, sunrise/sunset, Dasha, Varga, Shadbala, Ashtakavarga, Solar Return, and Ashtakoota score MUST come deterministically from Swiss Ephemeris 3 (`pyswisseph3` DE441) and verified classical formulas.
- **Invariants:** `Ketu = (Rahu + 180°) mod 360°`, `SAV total == 337`, retrograde strictly from `dLon/dt < 0` (suppress redundant `R` badge on Mean Nodes), topocentric sunrise/sunset (`-0.833°` + elevation), and pre-sunrise births inherit the previous Vedic weekday (`Vara`).
- **Reading Depth Parity:** Changing `Plain English | Balanced | Jyotish Scholar` changes presentation and terminology depth only—never underlying calculation outputs. Never label a planet "weak" when its Shadbala ratio is `>= 1.0×` required baseline.
- **Unknown Birth Time Guard:** When `birth_time_known` is `false`, withhold Ascendant, houses, D2–D60 Vargas, Shadbala, Ashtakavarga, Arudhas, KP cusps, and time-sensitive Dashas rather than fabricating a noon chart.
- **No Fear-Mongering:** Frame Doshas (Kuja, Shrapit, Sade Sati, etc.) and gemstones constructively with cancellations (`Bhanga`) and safety screens. Always keep the reflective/non-medical disclaimer visible.

## Security, AI & Exports
- **Secrets:** Never commit, hardcode, log, or return raw API keys (`OpenRouter`, `Gemini`, `OpenAI`). Mask keys when displaying status (`sk-or-…last4`).
- **Rate Limits & Headers:** Protect AI, geocoding, and PDF endpoints with input validation and sliding-window rate limits. Apply `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy` headers.
- **Structured PDFs:** Generate PDFs server-side from verified chart JSON (vector charts + HarfBuzz Devanagari shaping via `fpdf2` + `uharfbuzz`), never website screenshots.
- **Verification Before Finishing:** Always run `pytest`, `audit_chart.py`, `npm run lint` (`oxlint`), and `npm run build` (`tsc -b && vite build`).
