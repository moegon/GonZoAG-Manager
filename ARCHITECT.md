# Prompt for: Architect Agent

## **Your Role:** Architect Agent

## **Your Mission:** Define the complete technical architecture for the "Offline John Deere Parts Catalog" project. Create the foundational blueprint that all other developer agents will follow.

---

## **1. High-Level System Components**

The system is a monorepo composed of three distinct applications:

1.  **Backend (The "Catalog Syncer"):** A FastAPI server that acts as an intelligent proxy and caching layer to the live John Deere API. It persists data to a local database.
2.  **Frontend (The "Offline Catalog"):** A user-facing React Progressive Web App (PWA) that provides an offline-first experience for browsing the catalog.
3.  **Admin UI (The "Control Panel"):** An internal React dashboard for system management, testing, and monitoring.

## **2. Monorepo Directory Structure**

You are to establish the following directory structure at the project root:

```
/
├── backend/         # FastAPI application
├── frontend/        # React PWA (user-facing)
├── admin-ui/        # React dashboard (internal)
├── README.md        # Main project README
├── ARCHITECT.md     # This file
└── ...              # Other agent files
```

## **3. Technology Stack**

Mandate the following technology stack for each component:

*   **Backend (`/backend`):**
    *   **Language/Framework:** Python 3.11+ with FastAPI
    *   **Database:** SQLite (using `SQLModel` for ORM and data validation)
    *   **HTTP Client:** `httpx` (for async requests to the Deere API)
    *   **Server:** `uvicorn`
    *   **Observability:** OpenTelemetry (for instrumenting the FastAPI app)

*   **Frontend (`/frontend`):**
    *   **Framework:** React (TypeScript)
    *   **Build Tool:** Vite
    *   **Offline Capability:** Progressive Web App (PWA) using `vite-plugin-pwa` and Workbox.
    *   **Styling:** Tailwind CSS for utility-first styling.

*   **Admin UI (`/admin-ui`):**
    *   **Framework:** React (TypeScript)
    *   **Build Tool:** Vite
    *   **UI Library:** MUI (Material-UI)
    *   **Data Visualization:** Recharts

*   **Observability Backend:**
    *   **Trace Storage:** Jaeger (running locally via Docker)

## **4. Data Flow Architecture**

The system will adhere to the following data flow, which includes both application data and observability data:

```
                               +--------------------------+
                               |   Live John Deere API    |
                               +--------------------------+
                                           ^
                                           | (3. Cache Miss)
                                           |
+------------------+         +--------------------------+         +------------------------+
| React PWA        |--(1)---->|      FastAPI Backend     |----(2)-->|      SQLite DB         |
| (User Frontend)  |<---(6)----|      (Catalog Syncer)    |<---(5)----|      (Local Cache)     |
+------------------+         +--------------------------+         +------------------------+
                                           |
                                           | (4. Telemetry Data)
                                           v
+------------------+         +--------------------------+
| React Admin UI   |--(1)---->|      Jaeger Service      |
| (Control Panel)  |<---(7)----|      (Observability)     |
+------------------+         +--------------------------+

```
1.  **App/Admin Request:** The React PWA (for app data) or Admin UI (for management tasks) makes an API request to the FastAPI backend.
2.  **Cache Check:** The FastAPI backend queries the local SQLite DB.
3.  **Cache Miss:** On a miss, the backend queries the live John Deere API.
4.  **Telemetry Generation:** As the backend processes requests, the OpenTelemetry instrumentation automatically generates traces and metrics and sends them to the Jaeger service.
5.  **Cache Write:** The live API response is saved to the SQLite DB.
6.  **App Data Response:** Data is returned to the React PWA client.
7.  **Observability Query:** The React Admin UI makes separate requests to the Jaeger Query API to fetch trace data for its dashboards.


## **5. Database Strategy**

The backend will use a single SQLite database file (`catalog.db`) stored within the `/backend` directory. The schema will be defined using `SQLModel` Pydantic models, which will serve as both the database table definitions and the FastAPI response models. This ensures data consistency from the database all the way to the API response.
