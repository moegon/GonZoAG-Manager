# Developer Guide

This guide will help you get the GonZoAg-Manager project up and running locally.

## Prerequisites

- Python 3.11+
- Node.js 20+
- npm or yarn
- Docker (for running Jaeger locally)
- Git

## Repository Bootstrap

1. Clone the repository:
```bash
git clone <repository-url>
cd GonZoAg-Manager
```

2. Initialize git (if not already done):
```bash
git init
git checkout -b develop
```

3. Install pre-commit hooks:
```bash
pip install pre-commit
pre-commit install
```

## Bootstrap All Projects

Run the root bootstrap command to install dependencies for all projects:

```bash
make bootstrap
```

This will:
- Set up Python virtual environments for `backend` and `dashboard-api`
- Install Python dependencies
- Install Node.js dependencies for `admin-ui` and `frontend`

## Running Jaeger

Jaeger is used for distributed tracing. Run it locally using Docker:

```bash
docker run -d --name jaeger \
  -e COLLECTOR_OTLP_ENABLED=true \
  -p 16686:16686 \
  -p 4317:4317 \
  -p 4318:4318 \
  jaegertracing/all-in-one:latest
```

Access Jaeger UI at: http://localhost:16686

## Environment Setup

### Backend (`/backend`)

1. Copy the example environment file:
```bash
cd backend
cp .env.example .env
```

2. Set required environment variables:
```bash
export OTEL_SERVICE_NAME=catalog-api
export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://localhost:4317
export DATABASE_URL=sqlite:///catalog.db
export DEERE_API_BASE_URL=https://partscatalog.deere.com
```

3. Run the backend:
```bash
opentelemetry-instrument uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: http://localhost:8000

### Dashboard API (`/dashboard-api`)

1. Copy the example environment file:
```bash
cd dashboard-api
cp .env.example .env
```

2. Set required environment variables:
```bash
export JAEGER_QUERY_BASE_URL=http://localhost:16686/api
export AUTH_MODE=none
```

3. Run the dashboard API:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 9000
```

The API will be available at: http://localhost:9000

### Admin UI (`/admin-ui`)

1. Copy the example environment file:
```bash
cd admin-ui
cp .env.example .env
```

2. Set environment variables:
```bash
VITE_DASHBOARD_API_BASE_URL=http://localhost:9000
VITE_BACKEND_API_BASE_URL=http://localhost:8000
```

3. Run the development server:
```bash
npm run dev
```

The UI will be available at: http://localhost:5174

### Frontend (`/frontend`)

1. Copy the example environment file:
```bash
cd frontend
cp .env.example .env
```

2. Set environment variables:
```bash
VITE_API_BASE_URL=http://localhost:8000
```

3. Run the development server:
```bash
npm run dev
```

The UI will be available at: http://localhost:5173

## Service Ports

| Service | Port | URL |
|---------|------|-----|
| Backend API | 8000 | http://localhost:8000 |
| Dashboard API | 9000 | http://localhost:9000 |
| Admin UI | 5174 | http://localhost:5174 |
| Frontend | 5173 | http://localhost:5173 |
| Jaeger UI | 16686 | http://localhost:16686 |
| Jaeger OTLP (gRPC) | 4317 | http://localhost:4317 |

## Running All Services

To run all services at once, you'll need multiple terminal windows:

1. **Terminal 1 - Jaeger** (if not using Docker):
```bash
docker start jaeger
```

2. **Terminal 2 - Backend**:
```bash
cd backend
opentelemetry-instrument uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

3. **Terminal 3 - Dashboard API**:
```bash
cd dashboard-api
uvicorn main:app --reload --host 0.0.0.0 --port 9000
```

4. **Terminal 4 - Admin UI**:
```bash
cd admin-ui
npm run dev
```

5. **Terminal 5 - Frontend**:
```bash
cd frontend
npm run dev
```

## Development Workflow

1. Create a feature branch from `develop`:
```bash
git checkout develop
git checkout -b feature/your-feature
```

2. Make your changes and test locally:
```bash
make verify  # Run all lint, type-check, and tests
```

3. Commit your changes (pre-commit hooks will run automatically):
```bash
git commit -m "feat(scope): description"
```

4. Push and create a PR to `develop`:
```bash
git push origin feature/your-feature
```

## Make Targets

- `make bootstrap` - Install all dependencies
- `make verify` - Run all checks (lint, type-check, test)
- `make format` - Format all code
- `make lint` - Lint all code
- `make test` - Run all tests
- `make clean` - Clean build artifacts

## Troubleshooting

### Port Already in Use
If a port is already in use, either:
- Stop the existing service using that port
- Change the port in the service configuration

### Database Issues
If the database doesn't exist, it will be created automatically on first run. To reset:
```bash
cd backend
rm catalog.db
# Restart the backend
```

### OpenTelemetry Issues
Ensure Jaeger is running and accessible at `http://localhost:4317`. Check the Jaeger UI at `http://localhost:16686` to verify traces are being received.

### SSL Certificate Verification

**⚠️ Production Warning:** The backend HTTP clients currently have SSL verification disabled (`verify=False`) for local testing. This is acceptable for development but **must be configured properly for production**.

**For Local Development:**
- SSL verification is disabled to allow testing without certificate issues
- This is safe for local development only

**For Production Deployment:**
1. Enable SSL verification by setting `SSL_VERIFY=true` environment variable
2. Ensure your deployment environment has proper CA certificates installed
3. Update the code to respect the `SSL_VERIFY` environment variable
4. Test SSL verification before deploying

See `backend/README.md` for detailed production deployment instructions.

