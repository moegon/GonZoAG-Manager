# GonZoAg-Manager

**A comprehensive observability dashboard and offline-first parts catalog system**

[![CI Status](https://img.shields.io/badge/CI-Pending-orange)](https://github.com/your-org/GonZoAg-Manager)
[![Coverage](https://img.shields.io/badge/Coverage-88%25-green)](./COVERAGE_REPORT.md)
[![Version](https://img.shields.io/badge/Version-0.1.0-blue)](./VERSION)

## Project Overview

GonZoAg-Manager is a monorepo containing:
- **Catalog API**: FastAPI backend with OpenTelemetry instrumentation for syncing and serving parts catalog data
- **Dashboard API**: FastAPI BFF proxy to Jaeger Query API for observability data
- **Admin UI**: React/MUI observability dashboard for monitoring, trace exploration, and model sync management
- **Frontend PWA**: React Progressive Web App with offline capabilities for end-users

### Key Features

- ✅ **Model Sync**: Recursive synchronization of navigation trees, diagrams, and parts
- ✅ **Observability**: Distributed tracing with Jaeger integration
- ✅ **Offline Support**: PWA with service worker caching
- ✅ **Real-time Monitoring**: Live sync status tracking and progress updates
- ✅ **Data Browser**: Visual interface for inspecting cached database data
- ✅ **88% Test Coverage**: Comprehensive test suite for backend and dashboard API

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker (for Jaeger)

### Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd GonZoAg-Manager
   ```

2. **Bootstrap all projects:**
   ```bash
   make bootstrap
   ```

3. **Start Jaeger:**
   ```bash
   ./start_jaeger.sh
   # Or manually: docker run -d --name jaeger -p 16686:16686 -p 4317:4317 jaegertracing/all-in-one:latest
   ```

4. **Launch all services:**
   ```bash
   ./launch.sh  # macOS/Linux
   # or
   ./launch.ps1  # Windows
   ```

5. **Access the applications:**
   - Backend API: http://localhost:8000
   - Dashboard API: http://localhost:9000
   - Admin UI: http://localhost:5174
   - Frontend PWA: http://localhost:5173
   - Jaeger UI: http://localhost:16686

For detailed setup instructions, see [docs/dev-guide.md](./docs/dev-guide.md).

## Project Structure

```
GonZoAg-Manager/
├── backend/          # FastAPI Catalog API
├── dashboard-api/    # FastAPI Jaeger Proxy
├── admin-ui/         # React/MUI Admin Dashboard
├── frontend/         # React PWA
├── docs/             # Documentation
└── .github/          # CI/CD workflows
```

## Development

This project follows the **BMAD-METHOD** (Breakdown by Multi-Agent Development), using specialized AI agents for different components.

## 2. The BMAD Agents & Workflow

The development process is broken down by agent. Follow the files in this order:

1.  **`ARCHITECT.md`**
    *   **Agent:** Architect Agent
    *   **Purpose:** Defines the high-level system design, technology stack, data flow, and project structure. This is the foundational blueprint for the entire project.

2.  **`BACKEND_AGENT.md`**
    *   **Agent:** Backend Developer Agent
    *   **Purpose:** Provides detailed, step-by-step instructions to build the FastAPI data syncer and API backend. This agent is responsible for all server-side logic and database interactions.

3.  **`FRONTEND_AGENT.md`**
    *   **Agent:** Frontend Developer Agent
    *   **Purpose:** Provides detailed instructions to build the offline-first React Progressive Web App (PWA). This is the primary application the end-user (farmer) will interact with.

4.  **`ADMIN_UI_AGENT.md`**
    *   **Agent:** Admin UI Developer Agent
    *   **Purpose:** Provides detailed instructions to build the internal React control panel for managing, testing, and monitoring the system.

### Agent Documentation

1. **`ARCHITECT.md`** - System architecture and design
2. **`BACKEND_AGENT.md`** - Backend API implementation guide
3. **`FRONTEND_AGENT.md`** - Frontend PWA implementation guide
4. **`ADMIN_UI_AGENT.md`** - Admin UI implementation guide

## Development Workflow

1. Create a feature branch from `develop`:
   ```bash
   git checkout develop
   git checkout -b feature/your-feature
   ```

2. Make changes and test:
   ```bash
   make verify  # Run lint, type-check, and tests
   ```

3. Commit using Conventional Commits:
   ```bash
   git commit -m "feat(scope): description"
   ```

4. Push and create PR to `develop`

See [docs/git-workflow.md](./docs/git-workflow.md) for detailed workflow.

## Testing

- **Backend**: 88% coverage (63 tests)
- **Dashboard API**: 82% coverage (11 tests)
- **Admin UI**: Tests pending
- **Frontend**: Tests pending

Run tests:
```bash
make test              # All projects
cd backend && make test    # Backend only
cd dashboard-api && make test  # Dashboard API only
```

See [COVERAGE_REPORT.md](./COVERAGE_REPORT.md) for detailed coverage information.

## Documentation

- [Developer Guide](./docs/dev-guide.md) - Setup and development instructions
- [Git Workflow](./docs/git-workflow.md) - Branching and commit conventions
- [OAuth2 Setup](./docs/oauth2-setup.md) - Authentication configuration
- [Observability Dashboard](./docs/observability-dashboard.md) - Admin UI usage
- [Model Sync Logic](./docs/MODEL_SYNC_LOGIC.md) - Sync implementation details
- [Roadmap](./ROADMAP.md) - Development roadmap and milestones
- [Remaining Tasks](./REMAINING_TASKS.md) - Task tracking

## Roadmap

See [ROADMAP.md](./ROADMAP.md) for detailed development roadmap.

**Current Status:** ~85% Complete (MVP Ready)

**Next Milestones:**
- GitHub repository setup and CI/CD verification
- OAuth2 implementation
- Admin UI and Frontend testing
- Production deployment

## Contributing

1. Read [CONTRIBUTING.md](./CONTRIBUTING.md)
2. Follow [git workflow](./docs/git-workflow.md)
3. Ensure tests pass: `make verify`
4. Create PR to `develop`

## License

[Add your license here]

## Support

For issues and questions:
- Check [docs/dev-guide.md](./docs/dev-guide.md)
- Review [REMAINING_TASKS.md](./REMAINING_TASKS.md)
- See [PROJECT_STATUS.md](./PROJECT_STATUS.md) for current status
