# Frontend: Offline Catalog PWA

React Progressive Web App (PWA) that provides an offline-first experience for browsing the John Deere Parts Catalog.

## Features

- Offline-first architecture with service worker caching
- Equipment model search
- Navigation tree browsing
- Diagram and parts viewing
- Offline sync functionality

## Setup

1. Install dependencies:
```bash
npm install
```

2. Set environment variables (see `.env.example`):
```bash
VITE_API_BASE_URL=http://localhost:8000
```

3. Run the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:5173`.

## PWA Features

- App shell caching for instant loading
- Runtime caching for API responses
- Offline indicator
- Installable as a native app

## Development

- Run dev server: `npm run dev`
- Build: `npm run build`
- Preview production build: `npm run preview`
- Lint: `npm run lint`
- Type check: `npm run type-check`
- Test: `npm run test`

## Project Structure

- `src/App.tsx` - Main app component
- `src/pages/` - Page components
- `src/components/` - Reusable components

