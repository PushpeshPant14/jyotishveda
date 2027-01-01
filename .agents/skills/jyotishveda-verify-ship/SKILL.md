---
name: jyotishveda-verify-ship
description: >-
  Runs end-to-end verification, builds, and safe server lifecycle checks for
  JyotishVeda on Windows PowerShell. Use before finishing any feature, after
  editing backend or frontend code, or when resolving port 8000 / 5173 conflicts
  (WinError 10013 or vite:command-lock).
---

# JyotishVeda Verify & Ship

## Windows Port & URL Conventions

- **Frontend URL:** `http://localhost:5173/` (default Vite binds IPv6 `::1:5173`; `http://127.0.0.1:5173/` may time out unless `--host 127.0.0.1` is passed).
- **Backend URL:** `http://127.0.0.1:8000` (must match `API_BASE` in `frontend/src/types.ts`).
- **Avoid duplicate servers:** Check ports `8000` and `5173` before launching Uvicorn or Vite to prevent `[WinError 10013]` and `vite:command-lock`.

## Verification Checklist

Run the helper script from the repository root:

```powershell
.\.agents\skills\jyotishveda-verify-ship\scripts\verify_all.ps1
```

Or run steps individually:
1. **Backend unit tests:** `Set-Location backend; .\.venv\Scripts\pytest.exe -v`
2. **Ephem audit script:** `backend\.venv\Scripts\python.exe .agents\skills\jyotish-ephemeris-audit\scripts\audit_chart.py`
3. **Zero native date/time picker regression check:** Verify no `type="date"` or `type="time"` exist in `frontend/src/`.
4. **Frontend TypeScript + Vite build:** `Set-Location frontend; npm run build`
5. **Live API smoke test** (only if backend is already running on `127.0.0.1:8000`): hit `/api/health`, `/api/chart`, `/api/daily_weather`, `/api/synastry`, `/api/playbook`, `/api/sensitivity`, `/api/ephemeris_positions`.
