# Observability Dashboard MVP – Revised Plan

## 1. Repository Bootstrap & Git Controls
- Initialize a new GitHub repository (`mydealer-offline-catalog`) and set `main` as the protected default branch.
- Scaffold the monorepo locally, run `git init`, add a `.gitignore`, commit the clean baseline, and connect the GitHub remote.
- Create a long-lived `develop` branch for integration work; protect both `main` and `develop` with required PR reviews, status checks, and linear history.
- Add `.github/` workflows for CI (see Section 6), `CODEOWNERS`, pull-request template, and an issue template set.
- Install and configure `pre-commit` (formatters, linters, secrets/license scan) and enforce it via `husky` for JS packages and `pre-commit` hooks for Python; document bootstrap commands in `docs/dev-guide.md`.
- Adopt the Conventional Commits specification as the standard commit convention; add a `.commitlintrc` (or `commitizen`) to enforce commit messages and generate changelogs.

## 2. Iteration Protocol (Applies to Every Change)
- Branch naming: `feature/<scope>`, `fix/<scope>`, `chore/<scope>` branching from `develop`.
- Run `make verify` (aggregating lint, type-checks, tests, build) locally before committing.
- Use small, focused commits following Conventional Commits (`feat:`, `fix:`, `chore:`, etc.).
- Push branch, open PR to `develop`, link to tracking issue, fill PR template sections (scope, tests, docs).
- CI must pass and at least one reviewer must approve before merge; squash-and-merge with Conventional Commit compliant title.
- After merge, tag releases on `main` using automated release workflow (semantic version bump, changelog update).

## 3. Monorepo Layout & Scaffolding
```
/
├── backend/         # FastAPI catalog API (OpenTelemetry instrumented)
├── dashboard-api/   # FastAPI BFF proxy to Jaeger Query API
├── admin-ui/        # React/MUI observability + controls dashboard
├── frontend/        # React PWA (offline catalog)
├── docs/            # Developer guides, OAuth2 setup, git workflow
├── README.md        # High-level overview and quick start
└── revisedplan.md   # This plan
```
- Each app folder includes its own `README.md`, environment example files (`.env.example`), `Makefile`/`package.json` scripts, and localized lint/test configs.
- Root-level `Makefile` exposes `bootstrap`, `verify`, `format`, `test`, and `lint` targets delegating into subprojects.

## 4. Backend: Catalog API (`/backend`)
- Dependencies: `fastapi[all]`, `sqlmodel`, `httpx`, `alembic`, `opentelemetry-distro`, `opentelemetry-instrumentation-fastapi`, `opentelemetry-exporter-otlp`.
- Files:
  - `main.py`: FastAPI app, routers scaffold, OTEL env loading, CORS config.
  - `models.py`: EquipmentModel, NavigationNode, Diagram, Part models (SQLModel).
  - `db.py`: engine/session helpers, table creation utility.
  - `settings.py`: pydantic settings for database path, Deere API base, OTEL config.
  - `routers/`: endpoints defined in `BACKEND_AGENT.md`.
- Dev run: `opentelemetry-instrument uvicorn main:app --reload --host 0.0.0.0 --port 8000` with required OTEL env vars.
- Testing: pytest + coverage, integrate with CI `make backend-test` target.

## 5. Dashboard API: Jaeger Proxy (`/dashboard-api`)
- Purpose: secure BFF between browsers and Jaeger Query API.
- Dependencies: `fastapi`, `httpx`, `pydantic-settings`, `uvicorn`, optional `authlib` for OAuth2 toggle.
- Environment:
  - `JAEGER_QUERY_BASE_URL` (default `http://localhost:16686/api`).
  - `DASHBOARD_API_KEY` (optional for simple key auth).
  - `AUTH_MODE` in `{none, oauth2}` (default `none`).
- Files: `main.py`, `settings.py`, `security.py` (auth switch), `clients/jaeger.py` (HTTP client), `routers/observability.py` (services, traces endpoints).
- Define aggregations endpoint (e.g., `/api/metrics/summary`) that computes request rate, error rate, P95/P99 latency using Jaeger data to support Admin UI stat cards.
- Testing: pytest, HTTPX test client, contract tests against mocked Jaeger responses.

## 6. Admin UI (`/admin-ui`)
- Scaffolding: Vite React TS, MUI, Recharts, React Router, Axios.
- Structure:
  - `src/App.tsx`, `src/layout/Layout.tsx` (persistent sidebar + main content).
  - `src/pages/MonitoringDashboard.tsx`, `TraceExplorer.tsx`, `TraceDetail.tsx`, `ModelSyncManagement.tsx`, `DataBrowser.tsx`, `EndpointTester.tsx`.
  - `src/api/dashboardClient.ts` (axios pointing to dashboard API), `src/api/backendClient.ts` (to catalog backend).
- Features per ADMIN_UI_AGENT.md, using new metrics endpoint for stat cards.
- Testing: React Testing Library for pages/components, Cypress (optional) for happy-path flows.
- CI: run `npm run lint`, `npm run test -- --watch=false`, and build.

## 7. Frontend PWA (`/frontend`)
- Scaffolding: Vite React TS, Tailwind, Axios, `vite-plugin-pwa`.
- Components: `App.tsx`, `SearchPage.tsx`, `ModelDetailPage.tsx`, `DiagramView.tsx`, shared components (`Layout`, `SearchInput`, `NavigationTree`, `PartList`, `OfflineSyncButton`).
- PWA setup: `generateSW`, runtime caching for `GET /api/v1/**`, offline indicator.
- Testing: React Testing Library, Playwright (or Cypress) for offline flow.
- CI: run lint, unit tests, build, PWA asset verification (`workbox injectManifest` check if used).

## 8. Documentation & Governance Artifacts (`/docs`)
- `dev-guide.md`: repo bootstrap, prerequisites, `make bootstrap`, environment setup, running services.
- `git-workflow.md`: branching model, Conventional Commits reference, PR expectations, release tagging.
- `oauth2-setup.md`: instructions to enable OAuth2 toggle (issuer/client settings).
- `observability-dashboard.md`: usage guide for Admin UI, monitoring workflows.
- Root `CONTRIBUTING.md`: code standards, review process, definition of done.
- `CHANGELOG.md`: auto-generated via release workflow; ensure `VERSION` file in repo root.

## 9. GitHub Actions CI/CD
- Workflow: `.github/workflows/ci.yml` triggered on PRs and pushes to `develop`/`main`.
  - Jobs: `lint-and-test-backend`, `lint-and-test-dashboard-api`, `lint-and-test-admin-ui`, `lint-and-test-frontend`, `docs-check` (markdown lint, spell-check).
  - Use caching for pip/npm, run `make verify` at root.
- Workflow: `.github/workflows/release.yml` triggered on merges to `main` with semver tag creation, changelog update, Docker build (if needed), artifact upload.
- Enforcement: mark workflows as required checks in GitHub branch protection.

## 10. Testing & Quality Gates
- Minimum coverage thresholds for backend and dashboard-api (e.g., 80%) enforced in CI.
- Static analysis: `mypy` (backend, dashboard-api), `eslint` + `tsc --noEmit` (frontend, admin-ui).
- Secrets scanning: include `gitleaks` or `trufflehog` in pre-commit and CI.
- Dependency audit: `pip-audit` and `npm audit --production` in scheduled GitHub Action.

## 11. Deployment & Environment Notes
- Local dev ports: backend 8000, dashboard-api 9000, admin-ui 5174, frontend 5173, Jaeger UI 16686, OTLP gRPC 4317.
- Docker Compose (future iteration) to orchestrate services; capture in `docker-compose.yml` with GitHub Action build test.
- Document environment variable management (local `.env`, GitHub Actions secrets, future hosting environment variables).

## 12. Deliverables (MVP)
- Running Admin UI that lists services and traces via dashboard-api, includes Model Sync Management, Data Browser, Endpoint Tester tied to backend.
- Catalog API with OTEL instrumentation storing data in SQLite, exposing endpoints defined in `BACKEND_AGENT.md`.
- Dashboard API providing metrics aggregation and trace proxy with optional OAuth2 guard.
- Frontend PWA consuming backend, supporting offline sync flows.
- GitHub Actions pipelines passing, documentation published, and git governance automation in place.
