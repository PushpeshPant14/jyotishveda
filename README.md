# JyotishVeda — Ancient Vedic Astrology Observatory

A mathematically deterministic, source-cited **Vedic Astrology (Jyotisha)** web application powered by **Swiss Ephemeris 3 (DE441 built-in via `pyswisseph3`)**, FastAPI, React 19, TypeScript, Framer Motion, and server-side HarfBuzz vector PDF generation (`fpdf2` + `uharfbuzz`).

- **Live App:** [https://jyotishveda-production-5a6e58fc.up.railway.app](https://jyotishveda-production-5a6e58fc.up.railway.app)
- **Repository:** [https://github.com/PushpeshPant14/jyotishveda](https://github.com/PushpeshPant14/jyotishveda)

---

## Why It's Reliable
- **Zero LLM math:** Planetary longitudes, ayanamsa (Lahiri, KP, Raman, Yukteswar), Ascendant, house cusps, sunrise/sunset, Dashas, Vargas, Shadbala, Ashtakavarga, Solar Returns, Ashtakoota, and Synastry are calculated strictly by Swiss Ephemeris 3 (`DE441`) and verified classical formulas.
- **Topocentric sunrise & historical timezones:** Apparent upper-limb sunrise/sunset with `-0.833°` atmospheric refraction and city elevation; pre-sunrise births inherit the previous Vedic weekday (`Vara`). Uses IANA `tzdata` + `timezonefinder` with explicit DST ambiguity guards.
- **Honesty guards:** Unknown birth times intentionally withhold Lagna, houses, D2–D60 Vargas, Shadbala, Ashtakavarga, Arudhas, KP cusps, House Overlays, and time-sensitive Dashas rather than fabricating a noon chart. High-latitude Placidus breakdowns fall back cleanly to Sripati with a visible warning.
- **Ephemeris gender invariance:** Optional `Gender` (`unspecified | male | female`) never changes planetary math (`SAV = 337`, longitudes, Lagna stay bit-for-bit identical); it auto-sets directional **Bride → Groom** matching in Kundali Milan and adds classical *Stri Jataka* / *Purusha Jataka* Karaka focus (*Jupiter* / *Venus*).
- **Automated integrity checks (`29/29` `pytest` + `7/7` ephemeris audit):**
  - Sarvashtakavarga total = **337/337** across every chart (exact BAV sums verified).
  - `Ketu = (Rahu + 180°) mod 360°` (`0.0000″` error).
  - Retrograde strictly from `dLon/dt < 0` (redundant `R` badges suppressed on Mean Nodes).
  - Exact classical planet-specific combustion orbs (Moon 12°, Mars 17°, Mercury 14°/12° Rx, Jupiter 11°, Venus 10°/8° Rx, Saturn 15°).
  - Benchmark `15 May 1990, 10:30 IST, New Delhi`: Sunrise `05:30:48`, Sunset `19:04:27 IST`; J2000 Lahiri `23.857092°`.
  - Manglik/Bhanga reconciliation, Papa Samyam sums, directional `bride_is` swaps, `(planet, house)` overlay uniqueness, `0.00°` aspect orbs, non-romance lens hygiene, SSRF guards, security headers, rate limits, and PDF/CSV/JSON export validation.

---

## Flagship Features

### Dual-Audience Observatory UI
- **5-Group Sidebar & `78px` Compact Rail:** Organizes 21 unique views across **My Astrology**, **Predictions & Timing**, **Advanced Astrology**, **Relationships**, and **AI & Learning** — collapsing to a portaled slide-out drawer on mobile/tablet (`≤ 1024px`).
- **Solar Ivory (Dawn) & Cosmic Obsidian Themes:** Frosted Liquid Glass cards, `Fraunces` display serif + `Plus Jakarta Sans` UI sans with clean non-slashed tabular numerals (`tabular-nums lining-nums`), **`12px` hard font floor**, `<MotionConfig reducedMotion="user">`, and keyboard-accessible controls.
- **Reading Depth & Text Size Controls:** Global **`Plain English | Balanced | Jyotish Scholar`** toggle (persisted) paired with **`Comfortable | Large`** (`100%` / `112%`).
- **Birth Details Modal & Hybrid Location Autocomplete:** Custom `GlassDatePicker` / `GlassTimePicker` (zero native OS date/time inputs), hybrid cached OpenStreetMap Nominatim + offline city search (coordinates & historical IANA timezone derived automatically), optional **`Gender`**, school/ayanamsa settings, `Now`, and `Save`.
- **Calm, Non-Fatalistic Life-Domain Blueprints:** Combines single-house ease index with full multi-house blueprint potential, Dasha timing, constructive reframes, and 3-step growth guides across Career, Wealth, Love, Health, and Dharma.
- **Power Utilities:** `Checked · SAV 337` Calculation Audit Drawer, Unified **Planet Inspector Drawer**, **`Ctrl+K` / `⌘K` Command Palette**, **Shareable Cosmic Identity PNG** (Privacy Mode), JSON profile backup/import, **Clear All Local Data** (wipes all `jyotishveda_*` keys), and `±15 min` Birth Time Sensitivity slider.

### Deep Kundali Milan, Synastry Overlay & Relationship Dossier PDF
- **Kundali Milan (Traditional Matching):** Auto-detected Bride → Groom direction (`Auto | B = Bride | A = Bride`) + `Swap A ↔ B`, all 8 **Ashtakoota** factors expanded (North vs. South rule notes + symbolic Yoni polarity note), reconciled **Manglik (Lagna / Moon / Venus) + pass/fail Bhanga matrix**, expandable planet-by-planet **Papa Samyam**, **Jaimini UL 2nd & D9 Venus/Jupiter dignities**, **5-year dual-track Dasha & Sade Sati timeline**, and expandable **10 Poruthams** badging the 5 Essential checks.
- **Synastry Overlay (`Romance | Co-Founder | Friendship`):** Interactive **Dual-Ring Orrery** (hover/click dims unrelated chords, `Personal (7) | All (9)`, `AsA`/`AsB` markers), clickable **6 Dimension bars** with exact score drivers, **Inter-Chart Planetary Yogas** (`Positive | Mixed | Challenging`), **Mutual Life-Domain Impact Matrix (`A→B` & `B→A`)**, bespoke `(planet, house)` overlays, **`Degree / Tajika | Vedic Graha Drishti`** toggle, **Tara-Bala cross-check**, **Composite Midpoints**, and chart-driven **Key Alignment Conversations** with source badges. Non-romance lenses suppress marriage terms.
- **Combined Relationship Dossier PDF:** Split **`Export PDF`** menu exporting uncollapsed single-section PDFs or a complete multi-page **Relationship Dossier** (dual profile cards, glossary, D1/D9 vector charts + comparative table for both people, vector Dual-Ring Orrery, uncollapsed Milan & Synastry tables, `North / South / East` styles).

### Grounded AI Assistant & Universal Exports
- **Generic Live AI Models:** Supports **`openrouter/free`** auto-router + live OpenRouter catalog (`Free models only` toggle, searchable & editable custom model ID), Google Gemini, OpenAI, and custom **OpenAI-compatible endpoints** (with SSRF guards, `<think>` stripping, masked keys, rate limits, and 7-part offline deterministic fallback).
- **Structured Exports:** Server-side vector **PDFs** for every module (**English & हिंदी Devanagari** shaped via HarfBuzz) plus UTF-8 **JSON** and **CSV** (BOM-safe for Excel).

---

## Covered Ancient & Classical Traditions
1. **Panchanga & Muhurta** — Tithi, sunrise-based Vara, Nakshatra, Nitya Yoga, Karana, Abhijit/Brahma/Godhuli Muhurta, Rahu Kaal, Yamaganda, Gulika, Choghadiya, 24 Horas, and multi-day Muhurta scanner.
2. **Parashari (BPHS)** — Navagraha, Special Lagnas, Upagrahas, Bhava Chalit, **16 Shodashvarga** charts (`D1`–`D60`), **Vimshopaka Bala**, **Shadbala & Bhavabala**, **Ashtakavarga** (`SAV 337`), Panchadha Maitri, Graha Drishti, Avasthas, Yogas & Doshas.
3. **Dashas** — Vimshottari (MD/AD/PD), Yogini (36y), Ashtottari (108y), Jaimini Chara Dasha (K.N. Rao), and conditional Dashas.
4. **Jaimini Sutras** — 7 & 8 Chara Karakas, Karakamsa/Swamsa, Arudha Padas (`A1`–`A12` / `AL`–`UL`), Rashi Drishti, and Argala.
5. **KP System** — KP Ayanamsa + Placidus cusps, 249-sub Star/Sub/Sub-Sub lords, 4-level significators, and Ruling Planets.
6. **Bhrigu Nadi & BCP** — Directional trine degree chains, Karaka linkages, and Bhrigu Chakra Paddhati.
7. **Tajika / Varshaphala** — Sub-arcsecond Solar Return, Muntha, Varsheshwara, 12-month Mudda Dasha (`Top 3 Opportunity` / `Top 2 Caution`), 10 Sahams, and Tajika Yogas.
8. **Lal Kitab** — Pakka Ghar Kundli, sleeping houses, enemy co-tenants, and Rina indicators.
9. **Gochara & Prashna** — Live transits with Vedha, Sade Sati/Dhaiya & Double Transit, plus Prashna horary charts.
10. **Remedies & Life Playbook** — Dynamic Upayas, Mantras, Dana, Gemstone Safety Check, persistent Do's/Don'ts tracker, Wealth & Career blueprints.

---

## Tech Stack & Project Structure
- **Backend:** Python 3.13, FastAPI, Pydantic v2, `pyswisseph3` (DE441), `fpdf2`, `uharfbuzz`, `timezonefinder`, `tzdata`, `httpx`, `pytest`.
- **Frontend:** React 19, TypeScript, Vite 8, Framer Motion, Lucide Icons, `oxlint`.
- **Deployment:** Multi-stage `Dockerfile` (non-root runtime, FastAPI serves `/api/*` and built React SPA on `${PORT:-8000}`), `railway.json`, `render.yaml`.

```text
Astro-Ai/
├── backend/
│   ├── data/fonts/            # NotoSans + NotoSansDevanagari TTF fonts for PDFs
│   ├── jyotish/               # Ephemeris, Parashari, Vargas, Dashas, Jaimini, KP,
│   │                          # Playbook, Matching, Relationship Engine & Vector PDFs
│   ├── tests/                 # pytest suite (29 tests)
│   ├── main.py                # FastAPI API, security headers, rate limits & SPA fallback
│   └── requirements.txt       # Production Python dependencies
├── frontend/
│   ├── src/components/        # Observatory UI, Orrery, Pickers, Autocomplete, Tabs & Modals
│   ├── src/utils/             # Single-source Dasha sync & chart helpers
│   ├── src/index.css          # Solar Ivory & Cosmic Obsidian observatory design tokens
│   └── src/types.ts           # Shared types & env-aware API_BASE
├── .agents/skills/            # Project & verification skills
├── Dockerfile                 # Multi-stage production container
├── railway.json               # Railway deploy config
├── render.yaml                # Render Blueprint config
└── start.ps1                  # One-command Windows local startup
```

---

## Local Development & Verification

```powershell
# Start both servers on Windows PowerShell
.\start.ps1

# Or run manually:
# Terminal 1 — Backend (http://127.0.0.1:8000)
cd backend; .\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
# Terminal 2 — Frontend (http://localhost:5173/)
cd frontend; npm run dev
```

Run the full verification suite:
```powershell
.\backend\.venv\Scripts\python.exe .agents\skills\jyotish-ephemeris-audit\scripts\audit_chart.py
cd backend; .\.venv\Scripts\pytest.exe -v; cd ..
cd frontend; npm run lint; npm run build; cd ..
```

---

## Deployment & Environment Variables
Deployed on **Railway** via [`Dockerfile`](./Dockerfile) and [`railway.json`](./railway.json). Also compatible with Render Blueprint ([`render.yaml`](./render.yaml)).

| Variable | Side | Default | Purpose |
| --- | --- | --- | --- |
| `PORT` | Backend | `8000` | HTTP port injected by Railway/Render. |
| `ALLOWED_ORIGINS` | Backend | `*` | Comma-separated CORS allowlist for split-origin deploys. |
| `STATIC_DIR` | Backend | `./static` | Path to built Vite `dist/` served by FastAPI. |
| `OPENROUTER_API_KEY` | Backend | *(unset)* | Optional server-side OpenRouter key. |
| `GEMINI_API_KEY` | Backend | *(unset)* | Optional server-side Gemini key. |
| `OPENAI_API_KEY` | Backend | *(unset)* | Optional server-side OpenAI key. |
| `VITE_API_BASE_URL` | Frontend | `""` (prod) / `http://127.0.0.1:8000` (dev) | Override API origin for split deploys. |

---

## Licensing & Disclaimer
- **Licensing:** Uses `pyswisseph3` (Swiss Ephemeris 3, Astrodienst AG), distributed under **AGPL-3.0**. Public network deployments must make corresponding source code available under AGPL-3.0 (or obtain a commercial license from Astrodienst).
- **Disclaimer:** Astrology is a traditional cultural and reflective practice — not a substitute for medical, legal, financial, or psychological advice.
