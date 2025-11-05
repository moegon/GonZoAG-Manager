# Prompt for: Backend Developer Agent

## **Your Role:** Backend Developer Agent

## **Your Mission:** Implement the FastAPI "Catalog Syncer" API. You will build the server-side logic, database schema, and all endpoints required to power the frontend applications.

---

## **1. Project Setup**

1.  Navigate to the `/backend` directory.
2.  Create a Python virtual environment and activate it.
3.  Install all necessary dependencies. This includes FastAPI, database tools, and the OpenTelemetry distribution for automatic instrumentation:
    ```bash
    pip install "fastapi[all]" "sqlmodel" "httpx" "alembic" opentelemetry-distro opentelemetry-instrumentation-fastapi opentelemetry-exporter-otlp
    ```
4.  Set up `alembic` for database migrations.

## **2. OpenTelemetry Configuration**

In your main application file (e.g., `main.py`), you must configure OpenTelemetry to instrument your FastAPI application and export traces to Jaeger.

1.  **Set Environment Variables:** Before running your application, set the following environment variables to configure the OpenTelemetry SDK:
    ```bash
    export OTEL_SERVICE_NAME=catalog-api
    export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://localhost:4317
    ```

2.  **Instrument the App:** Use the `opentelemetry-instrument` command to run your application. This automatically applies the FastAPI instrumentation. Update your `uvicorn` run command like so:
    ```bash
    opentelemetry-instrument uvicorn main:app --host 0.0.0.0 --port 8000
    ```
    This setup will automatically capture all incoming requests as traces and send them to your local Jaeger instance.


## **2. Database Schema**

Using `sqlmodel`, define the following database models in a file named `models.py`. These models will represent your database tables.

*   **`EquipmentModel`**:
    *   `id` (primary key)
    *   `model_name` (e.g., "S680")
    *   `json_data` (a JSON field to store the raw response from the model search)
    *   `last_synced` (datetime)

*   **`NavigationNode`**:
    *   `id` (primary key)
    *   `model_id` (foreign key to `EquipmentModel`)
    *   `parent_id` (self-referential foreign key for tree structure)
    *   `node_title` (e.g., "Engine Parts")
    *   `json_data` (JSON field)

*   **`Diagram`**:
    *   `id` (primary key)
    *   `node_id` (foreign key to `NavigationNode`)
    *   `diagram_name`
    *   `image_base64` (string field to store the cached image)
    *   `json_data` (JSON field for part lists and metadata)

*   **`Part`**:
    *   `id` (primary key)
    *   `part_number` (e.g., "AXE21635")
    *   `part_name`
    *   `price_info` (JSON field for pricing and availability)
    *   `last_price_check` (datetime)

## **3. API Endpoints**

Implement the following endpoints. Each endpoint must include the caching logic described in `ARCHITECT.md`.

*   **`GET /api/v1/search/model`**:
    *   Accepts a `q` query parameter.
    *   Checks the `EquipmentModel` table for matches first.
    *   If no matches, queries the live Deere API, saves the results to the database, and returns them.

*   **`POST /api/v1/navigation/p/getChildren`**:
    *   Accepts a request body containing the parent model/node.
    *   Checks the `NavigationNode` table for children of the given parent.
    *   On a cache miss, queries the live API, saves the nodes, and returns them.

*   **`POST /api/v1/sidebyside/sidebysidePage`**:
    *   Accepts a request body for a specific diagram.
    *   Checks the `Diagram` table.
    *   On a cache miss, queries the live API, saves the diagram data (including parts list), and returns it.

*   **`POST /api/v1/image/getImage`**:
    *   Accepts a request body for a specific image `iid`.
    *   Checks the `Diagram` table for a cached `image_base64`.
    *   On a cache miss, queries the live API, saves the base64 string, and returns it.

*   **`POST /api/v1/integration/parts`**:
    *   Accepts a list of part numbers.
    *   This data is highly volatile. Always query the live API.
    *   Update the `price_info` and `last_price_check` for the corresponding parts in the `Part` table.

*   **`POST /api/v1/sync/model/{model_id}`**:
    *   This is a special endpoint for deep-syncing.
    *   It should trigger a background task (using FastAPI's `BackgroundTasks`) that recursively fetches all navigation nodes, diagrams, and parts for the given `model_id` and populates the database.
    *   Return an immediate `{"status": "sync_started"}` response.

## **4. Configuration**

Use environment variables for configuration. Create a `settings.py` file that loads:
*   `DEERE_API_BASE_URL`: The base URL for the live John Deere Parts Catalog API.
*   `DATABASE_URL`: The connection string for the SQLite database (e.g., `sqlite:///catalog.db`).
