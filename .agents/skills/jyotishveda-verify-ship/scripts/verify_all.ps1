# Runs full JyotishVeda verification without starting duplicate servers.
$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..\..\..\..")

Write-Host "`n[1/4] Checking for native date/time input regressions..." -ForegroundColor Cyan
$hits = Select-String -Path "$root\frontend\src\**\*.tsx", "$root\frontend\src\*.tsx" -Pattern 'type="date"|type="time"' -ErrorAction SilentlyContinue
if ($hits) {
    Write-Host "FAIL: Found native date/time inputs:" -ForegroundColor Red
    $hits | ForEach-Object { Write-Host "  $($_.Path):$($_.LineNumber): $($_.Line.Trim())" }
    exit 1
}
Write-Host "PASS: Zero native date/time inputs." -ForegroundColor Green

Write-Host "`n[2/4] Running astronomical audit script..." -ForegroundColor Cyan
& "$root\backend\.venv\Scripts\python.exe" "$root\.agents\skills\jyotish-ephemeris-audit\scripts\audit_chart.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "`n[3/4] Running backend pytest suite..." -ForegroundColor Cyan
Push-Location "$root\backend"
& ".\.venv\Scripts\pytest.exe" -v
$ptCode = $LASTEXITCODE
Pop-Location
if ($ptCode -ne 0) { exit $ptCode }

Write-Host "`n[4/4] Building frontend (tsc -b && vite build)..." -ForegroundColor Cyan
Push-Location "$root\frontend"
npm run build
$feCode = $LASTEXITCODE
Pop-Location
if ($feCode -ne 0) { exit $feCode }

Write-Host "`nALL JYOTISHVEDA VERIFICATION CHECKS PASSED!" -ForegroundColor Green
