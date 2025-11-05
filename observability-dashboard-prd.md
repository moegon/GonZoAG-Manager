# Custom Observability Dashboard: PRD & Architecture

This document outlines the requirements and technical design for a custom observability dashboard, following the BMAD-METHOD. The system will provide a secure, in-house solution for visualizing OpenTelemetry data.

**Project Vision:** To create a fast, intuitive, and secure monitoring dashboard that allows developers to trace requests, identify performance bottlenecks, and debug errors within our applications. The dashboard will consume data from a self-hosted OpenTelemetry backend (e.g., Jaeger) to ensure full data ownership and integrity.

---

## 1. The Analyst Agent's Findings (Requirements Gathering)

The Analyst Agent has interviewed stakeholders (developers, operations) to determine the core functionalities required for effective troubleshooting and system monitoring.

### Functional Requirements:
- **FR1: Service Overview:** The dashboard must display a list of all instrumented services that are reporting telemetry data.
- **FR2: Trace Exploration:** Users must be able to view a list of recent traces for a selected service.
- **FR3: Trace Filtering:** The trace list must be filterable by:
    - Time range (e.g., last 15 minutes, last hour, custom range).
    - Status (e.g., `OK`, `ERROR`).
    - Duration (e.g., traces longer than 500ms).
    - Service name.
- **FR4: Trace Visualization:** A selected trace must be displayed as a hierarchical timeline (Gantt chart), showing the parent-child relationships between spans.
- **FR5: Span Detail View:** Clicking on a span in the timeline must reveal a detail panel showing:
    - Service name and span name.
    - Start time and duration.
    - Status.
    - Attributes/Tags (key-value pairs).
    - Logs/Events associated with the span.
- **FR6: Aggregate Metrics (Phase 2):** The dashboard should provide high-level aggregate metrics per service, such as:
    - Request count over time.
    - Error rate (percentage of failed requests).
    - Latency percentiles (p50, p90, p95).

### Non-Functional Requirements:
- **NFR1: Security:** The dashboard must be accessible only to authorized users. All communication with the backend data source must be secure.
- **NFR2: Performance:** The UI must be responsive. Trace visualizations should render quickly, even for complex traces with hundreds of spans.
- **NFR3: Data Source:** The system must be designed to query the Jaeger Query API as its primary data source.

---

## 2. The PM Agent's Plan (Product Requirements Document)

The Project Manager Agent has converted the Analyst's findings into a concrete set of user stories and defined the scope for the Minimum Viable Product (MVP).

### User Stories:
- **As a Developer,** I want to see all my services in one place so I can get a high-level overview of my system's health.
- **As an On-Call Engineer,** I want to filter traces by error status so I can quickly find and diagnose the root cause of a production issue.
- **As a Performance Engineer,** I want to view a trace timeline so I can understand the flow of a request and identify services that are creating bottlenecks.
- **As a Developer,** I want to inspect the tags and logs of a specific span so I can get detailed context for debugging.

### MVP Feature Set:
1.  **Service List View:** A simple page listing all available services.
2.  **Trace List View:** A table view of traces for a selected service, including columns for status, duration, and start time. Includes basic filtering capabilities for status and time.
3.  **Trace Detail View:** A dedicated page that renders a trace timeline/Gantt chart.
4.  **Span Detail Panel:** A modal or side panel to display the details of a selected span.

---

## 3. The Architect Agent's Blueprint (System Architecture)

The Architect Agent has designed a scalable and secure architecture for the dashboard.

### Components:

1.  **Frontend (SPA):**
    - **Framework:** React with TypeScript for type safety and robust component-based UI.
    - **Styling:** A component library like Material-UI or Chakra UI for a consistent look and feel.
    - **Visualizations:** A charting library like `D3.js`, `Visx`, or `React-Flow` to render the trace timeline.
    - **State Management:** React Query or RTK Query for managing server state (fetching, caching, and updating data).

2.  **Backend (Dashboard API):**
    - **Framework:** Python with FastAPI for its high performance and automatic API documentation. (Node.js with Express is also a viable alternative).
    - **Purpose:** To act as a secure proxy (Backend for Frontend) between the user's browser and the Jaeger backend. This prevents exposing the Jaeger API directly and allows for custom authentication and data shaping.
    - **Endpoints:**
        - `GET /api/services`: Fetches the list of services from Jaeger.
        - `GET /api/traces`: Searches for traces based on query parameters (service, time, status) by calling the Jaeger Query API.
        - `GET /api/traces/{trace_id}`: Fetches the details of a single trace from Jaeger.

3.  **Data Source:**
    - **Primary:** Jaeger Query service (via its HTTP API). The Dashboard API will be a client to this service.

### Data Flow Diagram:
```
(User's Browser)      (Dashboard Frontend)
       |                      |
       |---[HTTPS Request]-->|
       |                      |---[API Call /api/traces]----->(Dashboard API Backend)
       |                      |                                     |
       |                      |                                     |---[Jaeger API Query]--->(Jaeger Query Service)
       |                      |                                     |                                |
       |                      |                                     |<--[Trace JSON Data]------|
       |                      |<--[Transformed JSON]-----------|
       |<--[Rendered HTML/JS]--|
```

### Security Model:
- The Dashboard API will be responsible for user authentication and authorization. It can be integrated with OAuth 2.0, OIDC, or a simple API key mechanism.
- All traffic between the browser, the Dashboard API, and the Jaeger service should be over TLS.

---

## 4. The Scrum Master Agent's Instructions (Initial Development Tasks)

The Scrum Master Agent has broken down the architecture into initial, actionable tasks for the Developer Agent.

### Sprint 1: Project Scaffolding & Backend Connectivity

- **Task 1.1: Setup Monorepo:**
  - Initialize a new project directory.
  - Create two subdirectories: `/dashboard-ui` and `/dashboard-api`.

- **Task 1.2: Initialize Frontend App:**
  - `cd dashboard-ui`
  - Run `npx create-react-app . --template typescript`
  - Install core dependencies: `npm install @mui/material @emotion/react @emotion/styled react-router-dom axios`

- **Task 1.3: Initialize Backend API:**
  - `cd dashboard-api`
  - Set up a Python virtual environment.
  - `pip install fastapi "uvicorn[standard]" httpx`
  - Create a `main.py` file.

- **Task 1.4: Implement Backend Proof-of-Concept:**
  - In `main.py`, create a `/api/services` endpoint.
  - This endpoint should use `httpx` to make a request to your Jaeger instance's `/api/services` endpoint.
  - Return the fetched data as a JSON response.
  - *Goal: Prove connectivity between the new backend and the Jaeger data source.*

- **Task 1.5: Implement Frontend Proof-of-Concept:**
  - In the React app, create a simple component that calls the `/api/services` endpoint on your Dashboard API.
  - Display the list of services on the page.
  - *Goal: Prove connectivity between the frontend and the new backend.*
