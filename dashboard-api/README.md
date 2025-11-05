# Dashboard API: Jaeger Proxy

FastAPI backend-for-frontend (BFF) that securely proxies requests to the Jaeger Query API and provides metrics aggregation.

## Features

- Secure proxy to Jaeger Query API
- Metrics aggregation endpoint
- Optional OAuth2 authentication
- CORS configuration for frontend access

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set environment variables (see `.env.example`):
```bash
export JAEGER_QUERY_BASE_URL=http://localhost:16686/api
export AUTH_MODE=none
```

4. Run the application:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 9000
```

## API Endpoints

- `GET /api/services` - List all services
- `GET /api/traces` - Search traces with filters
- `GET /api/traces/{trace_id}` - Get trace details
- `GET /api/metrics/summary` - Get aggregated metrics

## Authentication

By default, authentication is disabled (`AUTH_MODE=none`). To enable OAuth2, set `AUTH_MODE=oauth2` and configure the OAuth2 environment variables (see `docs/oauth2-setup.md`).

## Development

- Run tests: `make test`
- Run linter: `make lint`
- Format code: `make format`

