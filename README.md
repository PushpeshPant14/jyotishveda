# JyotishVeda — Ancient Vedic Astrology Observatory

A mathematically deterministic, source-cited **Vedic Astrology (Jyotisha)** web application powered by **Swiss Ephemeris 3 (DE441 built-in via `pyswisseph3`)** and a dual-audience **Liquid Glass Observatory** interface built with React, TypeScript, and Framer Motion.

- **Live App:** [https://jyotishveda-production-5a6e58fc.up.railway.app](https://jyotishveda-production-5a6e58fc.up.railway.app)
- **Repository:** [https://github.com/PushpeshPant14/jyotishveda](https://github.com/PushpeshPant14/jyotishveda)

---

## Why It's Reliable
- **Zero LLM math:** Planetary longitudes, ayanamsa (Lahiri, KP, Raman, Yukteswar), Ascendant, house cusps, sunrise/sunset, Dashas, Vargas, Shadbala, Ashtakavarga, and Solar Returns are calculated strictly by Swiss Ephemeris 3 (`DE441`) and classical algorithms.
- **Topocentric sunrise & historical timezones:** Apparent upper-limb sunrise/sunset with `-0.833°` atmospheric refraction and city elevation; pre-sunrise births inherit the previous Vedic weekday (`Vara`). Uses IANA `tzdata` + `timezonefinder` with explicit DST ambiguity guards.
- **Honesty guards:** Unknown birth times intentionally withhold Lagna, houses, D2–D60 Vargas, Shadbala, Ashtakavarga, Arudhas, KP cusps, and time-sensitive Dashas rather than fabricating a noon chart. High-latitude Placidus breakdowns fall back cleanly to Sripati with a visible warning.
- **Automated integrity checks (`20/20` `pytest` + `7/7` ephemeris audit):**
  - Sarvashtakavarga total = **337/337** across every chart (exact BAV sums verified).
  - `Ketu = (Rahu + 180°) mod 360°` (`0.0000″` error).
  - Retrograde computed strictly from `dLon/dt < 0` (redundant `R` tags suppressed on Mean Nodes).
  - Exact classical planet-specific combustion orbs (Moon 12°, Mars 17°, Mercury 14°/12° Rx, Jupiter 11°, Venus 10°/8° Rx, Saturn 15°).
  - Benchmark `15 May 1990, 10:30 IST, New Delhi`: Sunrise `05:30:48`, Sunset `19:04:27 IST`; J2000 Lahiri `23.857092°`.
  - Unknown-time `/api/match` & `/api/synastry` safety checks, Solar Return convergence `< 0.05″`, and SPA path-traversal guards.

---

## Flagship Features

### Dual-Audience Observatory UI
- **Collapsible Left Rail & Slim Top Header:** Separates the 5 **Core** views from 10 **Classical systems** on desktop (`256px` ↔ `68px` icon rail), collapsing into a portaled slide-out drawer on tablet/mobile (`≤ 1024px`).
- **Solar Ivory (Dawn) & Cosmic Obsidian Themes:** Layered frosted Liquid Glass cards, `Fraunces` display serif + `Plus Jakarta Sans` UI sans with clean non-slashed tabular numerals (`font-variant-numeric: tabular-nums lining-nums`), a **`12px` hard font floor**, and pointer-tracked glass sheen.
- **Reading Depth & Text Size Controls:** Global **`Plain English | Balanced | Jyotish Scholar`** toggle paired with a persisted **`Comfortable | Large`** (`100%` / `112%`) text-size switch.
- **Merged Birth Pill & Custom Glass Pickers:** Active chart pill in the header opens a centered portaled modal with custom `GlassDatePicker`, `GlassTimePicker` (zero native OS date/time inputs), offline search across 140+ cities, school/ayanamsa settings, `Now`, and `Save`.
- **Editorial Hero Spotlight & Asymmetric Overview:** Combines Core Identity (`Rising · Moon`), active Dasha season with live Antardasha progress bar, inline **Today's Energy** readout, sage/amber **Biggest Strength** & **Watch-Out** cards, **Top 3 Playbook Priorities**, and 5 transparent 0–100 **Life-Domain Scorecards**.
- **Unified Planet Inspector Drawer:** Clicking any planet in D1, D9, Navagraha, Shadbala, or the Orrery opens a spring-animated drawer with **`Plain English View`** and **`Master Astrologer Data`** (DE441 coordinates, speed, declination, D1/D2/D9/D10/D60 deity, 6-fold Shadbala breakdown, Vimshopaka, KP Star/Sub/Sub-Sub lords, and aspects).
- **Power Utilities:** Prominent **`Verified · SAV 337`** Calculation Audit Drawer (with one-click **Copy Audit**), **`Ctrl+K` / `⌘K` Command Palette**, **Shareable Cosmic Identity PNG** (`1080×1350` / `1200×630` with Privacy Mode), **Saved Profiles JSON export/import**, **±15 min Birth Time Sensitivity Slider**, structured **Print / PDF Report**, `ErrorBoundary` recovery, and `aria-live` toast feedback.

### Interactive Timing, Remedies & Matching
- **Midnight-Indigo Dasha Planetary Orrery:** Jewel-like astrolabe dial displaying zodiac signs, 27 Nakshatra ticks, luminous brass/gold rings for active MD/AD/PD lords, aspect (Drishti) vectors, live transiting Gochara planets, Double Transit highlights, Play/Pause time-lapse (`1× / 5× / 20×`), hover coordinate readout, and timeline scrubber synced via a single `getActiveDasha()` source of truth.
- **Life-Timeline Intensity Wave (Age 0–90) + Event Backtester:** Clickable curve with Selected Period Breakdown and **`+ Pin Life Event`** markers (`localStorage`) revealing the exact Dasha, transits, and Muntha active on past milestones.
- **Remedies & Life Playbook (7 Dynamic Sections):** Practical Upayas, Mantras, Dana, **Gemstone Safety Check** (flags functional benefics vs. stones to avoid), filterable Do's & Don'ts with a persistent action checklist, Strengths & Challenges (with Bhanga cancellations), **Wealth Blueprint** (D2 Hora + Indu Lagna + upcoming prosperity windows), and **Career Excellence Blueprint** (D10 + Atmakaraka/Amatyakaraka + 90-day strategy).
- **Today's Personal Cosmic Weather & Muhurta:** Daily 0–100 score (Chandrabala, Tarabala, Moon transit BAV, active PD), color-coded `Peak / Neutral / Avoid` time windows (Abhijit, Choghadiya, Rahu Kaal, Yamaganda, Gulika), and slow-moving transit / Sade Sati progress bars.
- **Match & Synastry Studio:** Modes for **Romance**, **Co-Founder / Business**, and **Friendship** with Ashtakoota (36 Gunas + cancellations), Dashakoota (10 Poruthams), Manglik/Kuja balance, D9 Navamsa cross-check, and a dual-ring synastry aspect wheel.
- **Year Ahead (Varshaphala):** Exact Solar Return (`Varsha Pravesh`) timestamp, Muntha, Varsheshwara, Tajika Yogas, and a 12-month Mudda Dasha calendar flagging **Top 3 Opportunity** and **Top 2 Caution** periods.

---

## Covered Ancient & Classical Traditions
1. **Panchanga & Muhurta** — Tithi, sunrise-based Vara, Nakshatra, Nitya Yoga, Karana (bisected end times), Abhijit/Brahma/Godhuli Muhurta, Rahu Kaal, Yamaganda, Gulika, Choghadiya, 24 Horas, Samvatsara/Masa/Ritu/Ayana, and multi-day personal Muhurta scanner.
2. **Parashari (BPHS)** — Navagraha, Special Lagnas, Upagrahas, Sripati Bhava Chalit shifts, **16 Shodashvarga** charts (D1–D60 incl. D60 deities & Parashari/Kashinath D2 toggle), **Vimshopaka Bala**, **Shadbala & Bhavabala**, **Ashtakavarga** (BAV/SAV + Shodhana + Shodhya Pinda), Panchadha Maitri, Graha Drishti, Avasthas, and source-cited Yogas & Doshas.
3. **Dashas** — Vimshottari (MD/AD/PD), Yogini (36y), Ashtottari (108y w/ applicability check), Jaimini Chara Dasha (K.N. Rao), and conditional Nakshatra Dasha checks.
4. **Jaimini Sutras** — 7 & 8 Chara Karakas, Karakamsa/Swamsa, Arudha Padas (A1–A12 / AL–UL with jump exceptions), Rashi Drishti, and Argala/Virodhargala.
5. **KP System** — KP Ayanamsa + Placidus cusps, 249-sub proportional Star/Sub/Sub-Sub lords, 4-level significators, and Ruling Planets.
6. **Bhrigu Nadi & BCP** — Directional trine degree chains, Karaka linkages, and Bhrigu Chakra Paddhati year activation.
7. **Tajika / Varshaphala** — Sub-arcsecond Solar Return, Muntha, Varsheshwara + Panchavargiya Bala, Mudda Dasha, 10 Sahams, and Tajika Yogas.
8. **Lal Kitab** — Distinct Pakka Ghar Kundli, sleeping houses, enemy co-tenants, and Rina indicators.
9. **Gochara & Prashna** — Live transits with Vedha, Sade Sati/Dhaiya & Double Transit, plus instant Prashna horary charts.
10. **Grounded Q&A & Optional BYOK AI** — 9 deterministic chart-cited quick questions plus optional Gemini/OpenAI free-form follow-ups (keys stored locally in `localStorage` only) with anti-hallucination placement verification.

---

## Tech Stack & Project Structure
- **Backend:** Python 3.13, FastAPI, Pydantic v2, `pyswisseph3` (DE441), `timezonefinder`, `tzdata`, `httpx`, `pytest`.
- **Frontend:** React 19, TypeScript, Vite 8, Framer Motion, Lucide Icons, `oxlint`.
- **Deployment:** 3-stage `Dockerfile` (non-root runtime, FastAPI serves `/api/*` and built React SPA on `${PORT:-8000}`), `railway.json`, `render.yaml`.

```text
Astro-Ai/
├── backend/
│   ├── jyotish/               # Ephemeris, Panchanga, Vargas, Parashari, Dashas,
│   │                          # Jaimini, KP, Nadi/Tajika/Lal Kitab, Playbook, Synastry
│   ├── tests/                 # pytest suite (20 tests)
│   ├── main.py                # FastAPI API + production SPA fallback
│   └── requirements.txt       # Production Python dependencies
├── frontend/
│   ├── src/components/        # Observatory UI, Orrery, Charts, Drawers & Tabs
│   ├── src/utils/             # Single-source Dasha sync & chart token helpers
│   ├── src/index.css          # Dawn & Obsidian Liquid Glass design tokens
│   └── src/types.ts           # Shared types & env-aware API_BASE
├── .agents/skills/            # 11 project & design verification skills
├── Dockerfile                 # Multi-stage production container
├── railway.json               # Railway deploy config
├── render.yaml                # Render Blueprint config
└── start.ps1                  # One-command Windows local startup
```

---

## Local Development

### Option A: One command (Windows PowerShell)
```powershell
.\start.ps1
```

### Option B: Manual
```powershell
# Terminal 1 — Backend (http://127.0.0.1:8000)
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — Frontend (http://localhost:5173)
cd frontend
npm run dev
```

> **Windows note:** Open **`http://localhost:5173/`** in your browser (Vite binds to IPv6 `::1:5173` by default, so `127.0.0.1:5173` may time out).

---

## Verification
Run the full automated check suite from the repo root:
```powershell
.\.agents\skills\jyotishveda-verify-ship\scripts\verify_all.ps1
```

Or run individual checks:
```powershell
# Astronomical audit benchmark
backend\.venv\Scripts\python.exe .agents\skills\jyotish-ephemeris-audit\scripts\audit_chart.py

# Backend unit & API tests (20 tests)
cd backend
.\.venv\Scripts\pytest.exe -v

# Frontend lint (oxlint) & production build
cd frontend
npm run lint
npm run build
```

---

## Deployment & Environment Variables
The repo is deployed live on **Railway** via the multi-stage [`Dockerfile`](./Dockerfile) and [`railway.json`](./railway.json). Pushes to `main` trigger automatic redeploys.

- **Deploy on Render (free tier option):** Use [render.com](https://render.com) → **New +** → **Blueprint** (auto-reads [`render.yaml`](./render.yaml)).
- **Deploy on Railway:** [railway.com](https://railway.com) → **New Project** → **Deploy from GitHub repo** (`PushpeshPant14/jyotishveda`).
- **Build & run locally with Docker:**
  ```powershell
  docker build -t jyotishveda .
  docker run -p 8000:8000 jyotishveda
  ```

| Variable | Side | Default | Purpose |
| --- | --- | --- | --- |
| `PORT` | Backend | `8000` | HTTP port (automatically injected by Railway/Render). |
| `ALLOWED_ORIGINS` | Backend | `*` | Comma-separated CORS allowlist (only needed for split-origin hosting). |
| `STATIC_DIR` | Backend | `./static` | Path to built Vite `dist/` served by FastAPI. |
| `GEMINI_API_KEY` | Backend | *(unset)* | Optional server-side Gemini key for **Insights & AI**. |
| `OPENAI_API_KEY` | Backend | *(unset)* | Optional server-side OpenAI key for **Insights & AI**. |
| `VITE_API_BASE_URL` | Frontend | `""` (prod) / `http://127.0.0.1:8000` (dev) | Override API origin for split deploys (e.g., Vercel + Render). |

---

## Licensing & Disclaimer
- **Licensing:** The backend uses `pyswisseph3` (Swiss Ephemeris 3, Astrodienst AG), distributed under **AGPL-3.0**. Public network deployments must make corresponding source code available under AGPL-3.0 (or obtain a commercial license from Astrodienst).
- **Disclaimer:** Astrology is a traditional cultural and reflective practice — not a substitute for medical, legal, financial, or psychological advice.
