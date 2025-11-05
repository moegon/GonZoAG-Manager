# Quick Start Guide

## Prerequisites Check

Run the verification script first:
```bash
./verify_setup.sh
```

This will check:
- Python 3, Node.js, npm are installed
- All project files are present
- Ports are available
- Scripts are executable

## Launch All Services

**macOS/Linux:**
```bash
./launch.sh
```

**Windows:**
```powershell
.\launch.ps1
```

The script will:
1. Create virtual environments (if needed)
2. Install dependencies (if needed)
3. Create `.env` files (if needed)
4. Start all 4 services:
   - Backend API (port 8000)
   - Dashboard API (port 9000)
   - Admin UI (port 5174)
   - Frontend (port 5173)

## Access Services

Once launched, access:
- **Backend API:** http://localhost:8000
- **Backend API Docs:** http://localhost:8000/docs
- **Dashboard API:** http://localhost:9000
- **Admin UI:** http://localhost:5174
- **Frontend:** http://localhost:5173
- **Jaeger UI:** http://localhost:16686 (if running)

## Test Model Sync

### 1. Search for a Model
```bash
python test_sync.py --search "combine"
```

### 2. List All Models
```bash
python test_sync.py --list
```

### 3. Sync a Model
```bash
# Replace 1 with actual model ID from search/list
python test_sync.py 1
```

This will:
- Start the sync
- Show real-time progress
- Display completion status

## Troubleshooting

### Services Won't Start

1. **Check logs:**
   ```bash
   tail -f logs/backend.log
   tail -f logs/dashboard-api.log
   ```

2. **Check if ports are in use:**
   ```bash
   lsof -i :8000
   lsof -i :9000
   ```

3. **Kill processes on ports:**
   ```bash
   lsof -ti:8000 | xargs kill -9
   ```

### Sync Not Working

1. **Verify backend is running:**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Check if models exist:**
   ```bash
   python test_sync.py --list
   ```

3. **If no models, search first:**
   ```bash
   python test_sync.py --search "S680"
   ```

### Environment Issues

If you see errors about missing dependencies:

1. **Backend:**
   ```bash
   cd backend
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Dashboard API:**
   ```bash
   cd dashboard-api
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Frontend/Admin UI:**
   ```bash
   cd frontend  # or admin-ui
   npm install
   ```

## Manual Service Start

If the launch script doesn't work, start services manually:

### Backend
```bash
cd backend
source venv/bin/activate
export OTEL_SERVICE_NAME=catalog-api
export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://localhost:4317
opentelemetry-instrument uvicorn main:app --reload --port 8000
```

### Dashboard API
```bash
cd dashboard-api
source venv/bin/activate
uvicorn main:app --reload --port 9000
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

## Stopping Services

**With launch script:** Press `Ctrl+C`

**Manually:**
```bash
# Kill by port
lsof -ti:8000 | xargs kill -9
lsof -ti:9000 | xargs kill -9
lsof -ti:5173 | xargs kill -9
lsof -ti:5174 | xargs kill -9
```

## Next Steps

1. **Start Jaeger** (for tracing):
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
   
   # Or if container exists:
   docker start jaeger
   ```

2. **Access Admin UI** to monitor syncs:
   - Open http://localhost:5174
   - Go to "Model Sync Management"
   - View sync status and progress

3. **Test Sync** with the test script:
   ```bash
   python test_sync.py --search "query"
   python test_sync.py <model_id>
   ```

