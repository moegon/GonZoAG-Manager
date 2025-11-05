# Admin UI: Control Panel

React-based internal dashboard for system management, monitoring, and observability.

## Features

- Monitoring dashboard with service metrics
- Trace explorer with filtering and visualization
- Model sync management
- Data browser for cached data
- Endpoint tester for API debugging

## Setup

1. Install dependencies:
```bash
npm install
```

2. Set environment variables (see `.env.example`):
```bash
VITE_DASHBOARD_API_BASE_URL=http://localhost:9000
VITE_BACKEND_API_BASE_URL=http://localhost:8000
```

3. Run the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:5174`.

## Development

- Run dev server: `npm run dev`
- Build: `npm run build`
- Lint: `npm run lint`
- Type check: `npm run type-check`
- Test: `npm run test`

## Project Structure

- `src/App.tsx` - Main app component with routing
- `src/layout/` - Layout components (sidebar, header)
- `src/pages/` - Page components
- `src/api/` - API client modules
- `src/components/` - Reusable components

