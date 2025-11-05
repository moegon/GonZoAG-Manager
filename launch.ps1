# GonZoAg-Manager Service Launcher (PowerShell)
# For Windows users

Write-Host "=== GonZoAg-Manager Service Launcher ===" -ForegroundColor Cyan

# Check prerequisites
Write-Host "`nChecking prerequisites..." -ForegroundColor Yellow

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Python is not installed" -ForegroundColor Red
    exit 1
}

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Node.js is not installed" -ForegroundColor Red
    exit 1
}

Write-Host "All prerequisites met" -ForegroundColor Green

# Create logs directory
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

# Start Backend
Write-Host "`nStarting Backend API (port 8000)..." -ForegroundColor Cyan
Set-Location backend

if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

& .\venv\Scripts\Activate.ps1

if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    @"
OTEL_SERVICE_NAME=catalog-api
OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://localhost:4317
DATABASE_URL=sqlite:///catalog.db
DEERE_API_BASE_URL=https://partscatalog.deere.com
"@ | Out-File -FilePath ".env" -Encoding utf8
}

Write-Host "Upgrading pip..." -ForegroundColor Yellow
pip install --quiet --upgrade pip 2>$null

Write-Host "Installing dependencies..." -ForegroundColor Yellow
if (Test-Path "requirements.txt") {
    pip install -q -r requirements.txt 2>$null
} else {
    Write-Host "requirements.txt not found, installing core dependencies..." -ForegroundColor Yellow
    pip install -q fastapi[all] sqlmodel httpx alembic opentelemetry-distro opentelemetry-instrumentation-fastapi opentelemetry-exporter-otlp pydantic-settings uvicorn[standard] 2>$null
}

Write-Host "Starting backend server..." -ForegroundColor Green
$env:OTEL_SERVICE_NAME = "catalog-api"
$env:OTEL_EXPORTER_OTLP_TRACES_ENDPOINT = "http://localhost:4317"
$backendProcess = Start-Process python -ArgumentList "-m", "opentelemetry.instrument", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload" -WindowStyle Hidden -PassThru
$backendProcess.Id | Out-File -FilePath "..\logs\backend.pid" -Encoding utf8

Set-Location ..
Start-Sleep -Seconds 3

# Start Dashboard API
Write-Host "`nStarting Dashboard API (port 9000)..." -ForegroundColor Cyan
Set-Location dashboard-api

if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

& .\venv\Scripts\Activate.ps1

if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    @"
JAEGER_QUERY_BASE_URL=http://localhost:16686/api
AUTH_MODE=none
"@ | Out-File -FilePath ".env" -Encoding utf8
}

Write-Host "Upgrading pip..." -ForegroundColor Yellow
pip install --quiet --upgrade pip 2>$null

Write-Host "Installing dependencies..." -ForegroundColor Yellow
if (Test-Path "requirements.txt") {
    pip install -q -r requirements.txt 2>$null
} else {
    Write-Host "requirements.txt not found, installing core dependencies..." -ForegroundColor Yellow
    pip install -q fastapi httpx pydantic-settings uvicorn[standard] authlib 2>$null
}

Write-Host "Starting dashboard API server..." -ForegroundColor Green
$dashboardProcess = Start-Process python -ArgumentList "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "9000", "--reload" -WindowStyle Hidden -PassThru
$dashboardProcess.Id | Out-File -FilePath "..\logs\dashboard-api.pid" -Encoding utf8

Set-Location ..
Start-Sleep -Seconds 2

# Start Admin UI
Write-Host "`nStarting Admin UI (port 5174)..." -ForegroundColor Cyan
Set-Location admin-ui

if (-not (Test-Path "node_modules")) {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    npm install --silent
}

Write-Host "Starting admin UI dev server..." -ForegroundColor Green
$adminProcess = Start-Process npm -ArgumentList "run", "dev" -WindowStyle Hidden -PassThru
$adminProcess.Id | Out-File -FilePath "..\logs\admin-ui.pid" -Encoding utf8

Set-Location ..
Start-Sleep -Seconds 3

# Start Frontend
Write-Host "`nStarting Frontend (port 5173)..." -ForegroundColor Cyan
Set-Location frontend

if (-not (Test-Path "node_modules")) {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    npm install --silent
}

Write-Host "Starting frontend dev server..." -ForegroundColor Green
$frontendProcess = Start-Process npm -ArgumentList "run", "dev" -WindowStyle Hidden -PassThru
$frontendProcess.Id | Out-File -FilePath "..\logs\frontend.pid" -Encoding utf8

Set-Location ..

Write-Host "`n=== All Services Started ===" -ForegroundColor Green
Write-Host "Backend API:    http://localhost:8000" -ForegroundColor White
Write-Host "Dashboard API:  http://localhost:9000" -ForegroundColor White
Write-Host "Admin UI:       http://localhost:5174" -ForegroundColor White
Write-Host "Frontend:       http://localhost:5173" -ForegroundColor White
Write-Host "`nLogs are in the logs/ directory" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow

# Keep script running
try {
    while ($true) {
        Start-Sleep -Seconds 1
    }
} finally {
    Write-Host "`nStopping services..." -ForegroundColor Yellow
    # Kill processes on ports
    Get-NetTCPConnection -LocalPort 8000,9000,5173,5174 -ErrorAction SilentlyContinue | 
        ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
}

