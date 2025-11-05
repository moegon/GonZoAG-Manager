# Backend: Catalog API

FastAPI backend that acts as an intelligent proxy and caching layer to the live John Deere API.

## Features

- OpenTelemetry instrumentation for distributed tracing
- SQLite database for local caching
- RESTful API endpoints for catalog operations
- Automatic caching of API responses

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
export OTEL_SERVICE_NAME=catalog-api
export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://localhost:4317
export DATABASE_URL=sqlite:///catalog.db
export DEERE_API_BASE_URL=https://partscatalog.deere.com
```

4. Run the application:
```bash
opentelemetry-instrument uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `GET /api/v1/search/model` - Search for equipment models
- `POST /api/v1/navigation/p/getChildren` - Get navigation children
- `POST /api/v1/sidebyside/sidebysidePage` - Get diagram data
- `POST /api/v1/image/getImage` - Get image by ID
- `POST /api/v1/integration/parts` - Get part information
- `POST /api/v1/sync/model/{model_id}` - Sync model data

## Development

- Run tests: `make test`
- Run linter: `make lint`
- Format code: `make format`

## Production Deployment

### SSL Certificate Configuration

**⚠️ IMPORTANT:** The code currently has SSL verification disabled (`verify=False`) for local testing. **This must be changed for production deployments.**

For production, you have two options:

1. **Enable SSL Verification (Recommended):**
   - Set the `SSL_VERIFY` environment variable to `true`
   - Ensure your system has proper CA certificates installed
   - Update the HTTP client initialization to use `verify=True` or remove the `verify=False` parameter

2. **Use Custom CA Bundle:**
   - Set `SSL_CA_BUNDLE` environment variable to the path of your CA certificate bundle
   - Update HTTP clients to use: `httpx.AsyncClient(verify=settings.ssl_ca_bundle)`

**Security Note:** Disabling SSL verification (`verify=False`) makes the application vulnerable to man-in-the-middle attacks. Never use this in production environments.

### Configuration Steps

1. Add SSL verification settings to your environment:
   ```bash
   export SSL_VERIFY=true
   # Optional: specify custom CA bundle
   export SSL_CA_BUNDLE=/path/to/ca-bundle.crt
   ```

2. Update the code to use environment-based SSL verification (see `settings.py` and router files)

3. Test SSL verification works correctly before deploying to production

