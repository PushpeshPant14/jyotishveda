# JyotishVeda — Reliable Ancient Vedic Astrology Suite

A mathematically deterministic, source-cited multi-tradition **Vedic Astrology (Jyotisha)** application powered by **Swiss Ephemeris 3 (DE441 built-in via `pyswisseph3`)**.

## Why It's Reliable
- **Zero LLM math:** Planetary longitudes, ayanamsa, Ascendant, house cusps, sunrise/sunset, Dashas, Vargas, Shadbala, Ashtakavarga, and Solar Returns are calculated strictly by Swiss Ephemeris 3 + classical algorithms.
- **Honesty guards:** Unknown birth times intentionally hide Ascendant, Bhavas, D2–D60 Vargas, Shadbala, Ashtakavarga, Arudhas, KP cusps, and time-sensitive Dashas rather than silently faking a noon chart. Ambiguous DST fall-back hours and high-latitude Placidus breakdowns are flagged explicitly.
- **Mathematical invariants verified (`pytest`):** Sarvashtakavarga = **337** across every chart, exact Rahu/Ketu 180° opposition, Lahiri J2000 reference check, Solar Return convergence < 0.05 arcsec, Vimshottari 120-year sum.
- **Offline-first:** Built-in DE441 ephemeris (1200–2400 AD) + 140+ Indian/global city gazetteer + deterministic grounded classical readings.

## Covered Ancient & Classical Traditions
1. **Panchanga & Muhurta** — Tithi, sunrise-based Vara, Nakshatra, Nitya Yoga, Karana (exact end times), Brahma/Abhijit/Godhuli Muhurta, Rahu Kaal, Yamaganda, Gulika Kaal, Day/Night Choghadiya, 24 Planetary Horas, Samvatsara/Masa/Ritu/Ayana, plus personal multi-day Muhurta Scanner (Tara Bala & Chandra Bala).
2. **Parashari (BPHS)** — Navagraha, Special Lagnas, Upagrahas/Aprakashya Grahas, Sripati Bhava Chalit shift detection, full **16 Shodashvarga** charts (D1–D60 incl. D60 deities & Parashari/Kashinath D2 toggle) + **Vimshopaka Bala**, **Shadbala** & **Bhavabala**, **Ashtakavarga** (BAV/SAV + Trikona/Ekadhipatya Shodhana + Shodhya Pinda), Panchadha Maitri, Graha Drishti (Virupa matrix), Avasthas, and source-cited Yogas & Doshas (with cancellations).
3. **Dashas (All Major Systems)** — Vimshottari (MD/AD/PD), Yogini (36y), Ashtottari (108y w/ applicability check), Jaimini Chara Dasha (K.N. Rao), and conditional Nakshatra Dasha eligibility checker.
4. **Jaimini Sutras** — 7 & 8 Chara Karakas, Karakamsa & Swamsa, all 12 Arudha Padas (AL..UL with 1st/7th jump exceptions), Rashi Drishti, Argala & Virodhargala.
5. **KP System (Krishnamurti Paddhati)** — Always uses KP Ayanamsa + Placidus cusps, exact 249-sub proportional Vimshottari Star/Sub/Sub-Sub lords, 4-level house significators, and Ruling Planets.
6. **Bhrigu Nadi & BCP** — Directional trine degree chains, Karaka linkages (1-5-9 / 2-12 / 7), and Bhrigu Chakra Paddhati year activation.
7. **Tajika / Varshaphala** — Sub-arcsecond Solar Return chart, Muntha, Varsheshwara + Panchavargiya Bala, Mudda Dasha, 10 Sahams, and Tajika Ithasala/Eshrafa Yogas.
8. **Lal Kitab** — Distinct fixed-house Pakka Ghar Kundli, sleeping houses, enemy co-tenants, and Rina indicators.
9. **Gochara, Prashna & Kundli Milan** — Live transits with Vedha, Sade Sati/Dhaiya & Double Transit; instant Prashna horary chart; North Indian Ashtakoota (36 Gunas) + South Indian Dashakoota (10 Poruthams) + Kuja Dosha balance.
10. **Grounded Readings & Optional BYOK AI** — 100% offline classical synthesis plus optional Gemini/OpenAI Q&A with automatic anti-hallucination placement checking.

## Quick Start

### Option A: One command (PowerShell)
```powershell
.\start.ps1
```

### Option B: Manual
```powershell
# Terminal 1 — Backend
cd backend
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 — Frontend
cd frontend
npm run dev
```
Open `http://localhost:5173`.

## Run Verification Tests
```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```

## Publish Online (One-URL Docker Deploy)
This repo includes a multi-stage [`Dockerfile`](./Dockerfile), [`render.yaml`](./render.yaml), and [`railway.json`](./railway.json) so FastAPI serves both `/api/*` and the built React frontend from a single HTTPS URL (zero CORS setup required).

1. **Push this folder to GitHub:**
   ```powershell
   git init
   git add .
   git commit -m "Initial JyotishVeda production release"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. **Deploy on Render (free tier available):**
   - Go to [render.com](https://render.com) → **New +** → **Blueprint** → select your GitHub repo.
   - Render detects `render.yaml` and builds the `Dockerfile` automatically. (Free instances sleep when idle and wake in ~30–50 seconds.)
3. **Or Deploy on Railway:**
   - Go to [railway.com](https://railway.com) → **New Project** → **Deploy from GitHub repo** → Railway detects `railway.json` & `Dockerfile` automatically.
4. **Optional server environment variables:**
   - `GEMINI_API_KEY` or `OPENAI_API_KEY` (optional; users can also enter their own BYOK key locally in the app).
   - `ALLOWED_ORIGINS` (defaults to `*`; set your public domain if hosting frontend separately).
   - `VITE_API_BASE_URL` (frontend build-time override only needed for split deployments like Vercel + Render; defaults to same-origin `""` in production builds).

> **Licensing note:** The backend uses `pyswisseph3` (Swiss Ephemeris 3, Astrodienst AG), which is distributed under **AGPL-3.0**. If you publish a modified version publicly as a network service, AGPL-3.0 requires making the corresponding source code available under AGPL-3.0 (or obtaining a commercial license from Astrodienst).
> **Disclaimer:** Astrology is a traditional cultural and reflective framework, not a substitute for medical, legal, financial, or psychological advice.
