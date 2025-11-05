#!/bin/bash

# GonZoAg-Manager Service Launcher
# Launches all services needed for development

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_section() {
    echo -e "\n${BLUE}=== $1 ===${NC}\n"
}

# Check if services are already running
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        return 0
    else
        return 1
    fi
}

# Kill process on port
kill_port() {
    if check_port $1; then
        print_warning "Port $1 is already in use. Attempting to free it..."
        lsof -ti:$1 | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
}

# Cleanup function
cleanup() {
    print_section "Cleaning up..."
    print_status "Stopping all services..."
    
    # Kill background jobs
    jobs -p | xargs kill 2>/dev/null || true
    
    # Kill processes on our ports
    kill_port 8000  # Backend
    kill_port 9000  # Dashboard API
    kill_port 5173  # Frontend
    kill_port 5174  # Admin UI
    
    print_status "Cleanup complete"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT TERM

print_section "GonZoAg-Manager Service Launcher"

# Check prerequisites
print_section "Checking Prerequisites"

if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed"
    exit 1
fi

if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed"
    exit 1
fi

if ! command -v npm &> /dev/null; then
    print_error "npm is not installed"
    exit 1
fi

print_status "All prerequisites met"

# Check for Jaeger
print_section "Checking Jaeger"
if ! check_port 16686; then
    print_warning "Jaeger UI not detected on port 16686"
    print_warning ""
    print_warning "To start Jaeger, run:"
    print_warning "  docker run -d --name jaeger \\"
    print_warning "    -e COLLECTOR_OTLP_ENABLED=true \\"
    print_warning "    -p 16686:16686 \\"
    print_warning "    -p 4317:4317 \\"
    print_warning "    -p 4318:4318 \\"
    print_warning "    jaegertracing/all-in-one:latest"
    print_warning ""
    print_warning "Or if Jaeger is already running:"
    print_warning "  docker start jaeger"
    print_warning ""
    print_warning "Continuing without Jaeger (tracing will be disabled)..."
else
    print_status "✓ Jaeger UI detected on port 16686"
    print_status "  Access at: http://localhost:16686"
    
    # Also check OTLP port
    if check_port 4317; then
        print_status "✓ Jaeger OTLP collector detected on port 4317"
    else
        print_warning "Jaeger OTLP collector not detected on port 4317"
        print_warning "Traces may not be collected properly"
    fi
fi

# Create logs directory first
print_section "Preparing Logs"
mkdir -p logs
touch logs/backend.log logs/dashboard-api.log logs/admin-ui.log logs/frontend.log 2>/dev/null || true
print_status "Logs directory ready"

# Free ports
print_section "Freeing Ports"
kill_port 8000
kill_port 9000
kill_port 5173
kill_port 5174

# Start Backend
print_section "Starting Backend API (port 8000)"
cd backend
if [ ! -d "venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
if [ ! -f ".env" ]; then
    print_warning "No .env file found. Creating from example..."
    cat > .env << EOF
OTEL_SERVICE_NAME=catalog-api
OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://localhost:4317
DATABASE_URL=sqlite:///catalog.db
DEERE_API_BASE_URL=https://partscatalog.deere.com
EOF
fi

print_status "Upgrading pip..."
pip install --quiet --upgrade pip 2>/dev/null || true

print_status "Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -q -r requirements.txt
else
    print_warning "requirements.txt not found, installing core dependencies..."
    pip install -q fastapi[all] sqlmodel httpx alembic opentelemetry-distro opentelemetry-instrumentation-fastapi opentelemetry-exporter-otlp pydantic-settings uvicorn[standard]
fi

print_status "Starting backend server..."
# Load environment variables
if [ -f ".env" ]; then
    set -a
    source .env
    set +a
fi

# Ensure OTEL env vars are set (fallback to defaults)
export OTEL_SERVICE_NAME=${OTEL_SERVICE_NAME:-catalog-api}
export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=${OTEL_EXPORTER_OTLP_TRACES_ENDPOINT:-http://localhost:4317}

# Start server (ensure logs directory exists)
mkdir -p ../logs
opentelemetry-instrument uvicorn main:app --host 0.0.0.0 --port 8000 --reload > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
cd ..
sleep 10

if check_port 8000; then
    print_status "✓ Backend API running on http://localhost:8000"
    print_status "  API docs: http://localhost:8000/docs"
else
    print_error "Backend failed to start. Check logs/backend.log"
    print_error "Last 10 lines of log:"
    tail -n 10 logs/backend.log 2>/dev/null || echo "  (log file not found)"
    exit 1
fi

# Start Dashboard API
print_section "Starting Dashboard API (port 9000)"
cd dashboard-api
if [ ! -d "venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
if [ ! -f ".env" ]; then
    print_warning "No .env file found. Creating from example..."
    cat > .env << EOF
JAEGER_QUERY_BASE_URL=http://localhost:16686/api
AUTH_MODE=none
EOF
fi

print_status "Upgrading pip..."
pip install --quiet --upgrade pip 2>/dev/null || true

print_status "Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -q -r requirements.txt
else
    print_warning "requirements.txt not found, installing core dependencies..."
    pip install -q fastapi httpx pydantic-settings uvicorn[standard] authlib
fi

print_status "Starting dashboard API server..."
# Load environment variables
if [ -f ".env" ]; then
    set -a
    source .env
    set +a
fi

# Start server (ensure logs directory exists)
mkdir -p ../logs
uvicorn main:app --host 0.0.0.0 --port 9000 --reload > ../logs/dashboard-api.log 2>&1 &
DASHBOARD_PID=$!
cd ..
sleep 2

if check_port 9000; then
    print_status "✓ Dashboard API running on http://localhost:9000"
else
    print_error "Dashboard API failed to start. Check logs/dashboard-api.log"
    print_error "Last 10 lines of log:"
    tail -n 10 logs/dashboard-api.log 2>/dev/null || echo "  (log file not found)"
    exit 1
fi

# Start Admin UI
print_section "Starting Admin UI (port 5174)"
cd admin-ui
if [ ! -d "node_modules" ]; then
    print_status "Installing dependencies..."
    npm install --silent
fi

print_status "Starting admin UI dev server..."
mkdir -p ../logs
npm run dev > ../logs/admin-ui.log 2>&1 &
ADMIN_UI_PID=$!
cd ..
sleep 3

if check_port 5174; then
    print_status "✓ Admin UI running on http://localhost:5174"
else
    print_error "Admin UI failed to start. Check logs/admin-ui.log"
    print_error "Last 10 lines of log:"
    tail -n 10 logs/admin-ui.log 2>/dev/null || echo "  (log file not found)"
    print_warning "This might be normal if Vite is still starting..."
    sleep 2
    if check_port 5174; then
        print_status "✓ Admin UI is now running"
    else
        exit 1
    fi
fi

# Start Frontend
print_section "Starting Frontend (port 5173)"
cd frontend
if [ ! -d "node_modules" ]; then
    print_status "Installing dependencies..."
    npm install --silent
fi

print_status "Starting frontend dev server..."
mkdir -p ../logs
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..
sleep 3

if check_port 5173; then
    print_status "✓ Frontend running on http://localhost:5173"
else
    print_error "Frontend failed to start. Check logs/frontend.log"
    print_error "Last 10 lines of log:"
    tail -n 10 logs/frontend.log 2>/dev/null || echo "  (log file not found)"
    print_warning "This might be normal if Vite is still starting..."
    sleep 2
    if check_port 5173; then
        print_status "✓ Frontend is now running"
    else
        exit 1
    fi
fi

# Logs directory already created at start

# Save PIDs
echo $BACKEND_PID > logs/backend.pid
echo $DASHBOARD_PID > logs/dashboard-api.pid
echo $ADMIN_UI_PID > logs/admin-ui.pid
echo $FRONTEND_PID > logs/frontend.pid

# Summary
print_section "All Services Started"
echo ""
print_status "Backend API:        http://localhost:8000"
print_status "Dashboard API:     http://localhost:9000"
print_status "Admin UI:          http://localhost:5174"
print_status "Frontend:          http://localhost:5173"
print_status "Jaeger UI:         http://localhost:16686"
echo ""
print_status "Logs are in the logs/ directory"
print_status "Press Ctrl+C to stop all services"
echo ""

# Wait for user interrupt
wait

