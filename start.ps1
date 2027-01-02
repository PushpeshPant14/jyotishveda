# Launches both the FastAPI Swiss Ephemeris backend and Vite React frontend
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Starting JyotishVeda Backend (http://127.0.0.1:8000)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\backend'; .\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload"
Start-Sleep -Seconds 2
Write-Host "Starting JyotishVeda Frontend (http://localhost:5173)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\frontend'; npm run dev"
Write-Host "Open http://localhost:5173 in your browser." -ForegroundColor Green
