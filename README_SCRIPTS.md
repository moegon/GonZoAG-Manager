# Launch and Test Scripts

This directory contains scripts to launch all services and test the sync functionality.

## Quick Start

### Launch All Services

**macOS/Linux:**
```bash
./launch.sh
```

**Windows (PowerShell):**
```powershell
.\launch.ps1
```

This will:
- Start Backend API on port 8000
- Start Dashboard API on port 9000
- Start Admin UI on port 5174
- Start Frontend on port 5173
- Create necessary `.env` files if missing
- Install dependencies if needed

**Note:** Make sure Jaeger is running:
```bash
# Quick start (recommended)
./start_jaeger.sh

# Or manually:
docker run -d --name jaeger \
  -e COLLECTOR_OTLP_ENABLED=true \
  -p 16686:16686 \
  -p 4317:4317 \
  -p 4318:4318 \
  jaegertracing/all-in-one:latest

# Or start existing container:
docker start jaeger
```

### Test Model Sync

**List all models:**
```bash
python test_sync.py --list
```

**Search for models:**
```bash
python test_sync.py --search "S680"
```

**Sync a model (with monitoring):**
```bash
python test_sync.py 1
```

**Sync a model (without monitoring):**
```bash
python test_sync.py 1 --no-monitor
```

**Monitor an existing sync:**
```bash
python test_sync.py 1
```

## Script Details

### launch.sh / launch.ps1

Orchestration script that:
- Checks prerequisites (Python, Node.js)
- Creates virtual environments if needed
- Creates `.env` files from templates
- Installs dependencies
- Starts all services in background
- Provides cleanup on Ctrl+C

**Features:**
- Automatic port conflict detection and resolution
- Colored output for better readability
- Logs written to `logs/` directory
- Process IDs saved for cleanup

**Logs:**
- `logs/backend.log`
- `logs/dashboard-api.log`
- `logs/admin-ui.log`
- `logs/frontend.log`

### test_sync.py

Python script to test and monitor model syncs.

**Features:**
- List all models in database
- Search for models by name
- Start sync for a model
- Real-time progress monitoring
- Colored progress bar
- Status updates every 2 seconds

**Usage Examples:**

```bash
# List all models
python test_sync.py --list

# Search for models
python test_sync.py --search "combine"

# Sync model ID 1 and monitor progress
python test_sync.py 1

# Sync model ID 1 without monitoring
python test_sync.py 1 --no-monitor

# Monitor with custom polling interval (default: 2 seconds)
python test_sync.py 1 --poll-interval 5
```

**Output Example:**
```
[10:30:15] Model: S680 Combine (ID: 1)
[10:30:15] Current Status: not_synced
[10:30:15] Starting sync...
[10:30:15] Sync started: sync_started
[10:30:16] Monitoring sync for model 1 (S680 Combine)
[PROGRESS] Status: SYNCING | [████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 25/100 nodes (25.0%) - Engine Parts (Level 1) | Elapsed: 45s
[10:32:00] ✓ Sync completed successfully!
[10:32:00]   Nodes: 100
[10:32:00]   Diagrams: 45
[10:32:00]   Completed at: 2024-01-15T10:32:00Z
```

## Manual Service Launch

If you prefer to launch services manually:

### Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
export OTEL_SERVICE_NAME=catalog-api
export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://localhost:4317
opentelemetry-instrument uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Dashboard API
```bash
cd dashboard-api
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 9000
```

### Admin UI
```bash
cd admin-ui
npm run dev
```

### Frontend
```bash
cd frontend
npm run dev
```

## Troubleshooting

### Port Already in Use

The launch script will attempt to free ports automatically. If it fails:

**macOS/Linux:**
```bash
lsof -ti:8000 | xargs kill -9
lsof -ti:9000 | xargs kill -9
lsof -ti:5173 | xargs kill -9
lsof -ti:5174 | xargs kill -9
```

**Windows:**
```powershell
Get-NetTCPConnection -LocalPort 8000,9000,5173,5174 | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

### Services Not Starting

1. Check logs in `logs/` directory
2. Verify prerequisites are installed
3. Check if ports are available
4. Ensure `.env` files are created correctly

### Sync Not Working

1. Verify backend is running: `curl http://localhost:8000/health`
2. Check if model exists: `python test_sync.py --list`
3. Search for a model first: `python test_sync.py --search "query"`
4. Check backend logs for errors

## Stopping Services

**With launch script:**
- Press `Ctrl+C` in the terminal running `launch.sh`

**Manually:**
- Kill processes using the port numbers above
- Or use the process IDs saved in `logs/*.pid` files

