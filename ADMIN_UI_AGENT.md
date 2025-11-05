# Prompt for: Admin UI Developer Agent

## **Your Role:** Admin UI Developer Agent

## **Your Mission:** Implement the internal "Control Panel" for the Offline Parts Catalog system. You will build a comprehensive and easy-to-use dashboard using React and MUI (Material-UI).

---

## **1. Project Setup**

1.  Navigate to the `/admin-ui` directory.
2.  Initialize a new React project using Vite with the TypeScript template:
    ```bash
    npm create vite@latest . -- --template react-ts
    ```
3.  Install all necessary dependencies:
    ```bash
    npm install @mui/material @emotion/react @emotion/styled @mui/x-data-grid @mui/icons-material axios recharts react-router-dom
    ```
4.  Set up a basic layout with a persistent sidebar for navigation and a main content area.

## **2. Data Sources**

This Admin UI will query two distinct APIs:
1.  **Our FastAPI Backend (`http://localhost:8000`):** For all management and control-related tasks.
2.  **Jaeger Query API (`http://localhost:16686`):** For all observability, tracing, and monitoring data.

## **3. Views and Features**

Implement the following views, accessible from a persistent sidebar.

### **--- Observability ---**

### **View 1: Monitoring Dashboard**

*   **Purpose:** Provide a real-time overview of the FastAPI backend's health and performance.
*   **Data Source:** Jaeger API
*   **Components:**
    *   **Stat Cards:** Display key service metrics: "Request Rate (req/s)", "Error Rate (%)", "P95 Latency (ms)".
    *   **Service Health:** A list of all instrumented services (just `catalog-api` for now) with their key metrics.
    *   **Latency Chart:** A `LineChart` (Recharts) showing the P95/P99 latency over the last hour.

### **View 2: Trace Explorer**

*   **Purpose:** Search for and visualize individual request traces.
*   **Data Source:** Jaeger API (`/api/traces`)
*   **Implementation:**
    *   A search form to filter traces by service, endpoint (e.g., `/api/v1/search/model`), status (error/ok), and time range.
    *   A results table showing a list of matching traces, with columns for trace ID, duration, status, and timestamp.
    *   Clicking a trace should navigate to a detailed view that renders the full trace as a timeline/Gantt chart, showing the hierarchy of spans.

### **--- Management & Control ---**

### **View 3: Model Sync Management**

*   **Purpose:** A dedicated UI for managing the offline sync process for each model.
*   **Data Source:** FastAPI Backend
*   **Implementation:**
    *   Display a table of all equipment models found via the search.
    *   Each row should show the model name, its last sync date, and its sync status (e.g., "Not Synced", "Syncing", "Synced").
    *   Each row should have a "Start Sync" button that calls the `POST /api/v1/sync/model/{model_id}` endpoint.

### **View 4: Data Browser**

*   **Purpose:** Allow an administrator to browse the contents of the cached data in the SQLite database.
*   **Data Source:** FastAPI Backend
*   **Implementation:**
    *   Use the MUI `DataGrid` component (`@mui/x-data-grid`) for a powerful table view.
    *   Create separate sub-views for each main table: "Models", "Nodes", "Diagrams", "Parts".
    *   For each view, fetch the data from a new set of simple `GET` endpoints on the backend (e.g., `GET /api/v1/db/models`).

### **View 5: Endpoint Tester**

*   **Purpose:** Allow developers to manually test the FastAPI backend endpoints.
*   **Data Source:** FastAPI Backend
*   **Implementation:**
    *   A simple UI to send requests to the management API endpoints and view the raw JSON response. This is useful for debugging the control panel itself.

## **3. API Interaction**

Create a dedicated API client module (e.g., `apiClient.ts`) using `axios` to handle all communication with the FastAPI backend. This client should be configured to handle API errors gracefully and display notifications to the user (e.g., using a Snackbar component from MUI).

---

## **4. Common Issues & Fixes**

This section documents common compile issues, TypeScript errors, and build problems encountered during development, along with their solutions. **Always refer to this section before creating new components or making changes.**

### **4.1 TypeScript Configuration**

**Issue**: TypeScript cannot resolve `import.meta.env` types  
**Solution**: Ensure `src/vite-env.d.ts` exists with proper type declarations:
```typescript
/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_DASHBOARD_API_BASE_URL?: string
  readonly VITE_BACKEND_API_BASE_URL?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
```

### **4.2 Type Safety Best Practices**

**Always use explicit types for:**
- **Event Handlers**: Use `SelectChangeEvent<string>` for MUI Select components, `React.ChangeEvent<HTMLInputElement>` for TextField inputs
- **Map Callbacks**: Always type the callback parameter (e.g., `services.map((service: string) => ...)`)
- **State Variables**: Avoid `any[]` - use proper types like `Array<{ name: string; latency: number }>`
- **Error Handling**: Use `unknown` instead of `any` in catch blocks, then type guard:
  ```typescript
  catch (error: unknown) {
    const errorMessage = error instanceof Error ? error.message : 'Unknown error'
    // handle error
  }
  ```

### **4.3 Common TypeScript Errors**

#### **Implicit Any Types**
**Error**: `Parameter 'e' implicitly has an 'any' type`  
**Fix**: Add explicit type annotations:
```typescript
// ❌ Bad
onChange={(e) => setValue(e.target.value)}

// ✅ Good
onChange={(e: SelectChangeEvent<string>) => setValue(e.target.value)}
onChange={(e: React.ChangeEvent<HTMLInputElement>) => setValue(e.target.value)}
```

#### **Type Comparison Errors**
**Error**: `This comparison appears to be unintentional because the types 'string | number' and 'boolean' have no overlap`  
**Fix**: Compare with compatible types:
```typescript
// ❌ Bad - comparing string|number with boolean
tag.value === true

// ✅ Good - compare with string or number
tag.value === 'true' || tag.value === 1 || tag.value === '1'
```

#### **Unused Variables/Imports**
**Error**: `'VariableName' is declared but its value is never read`  
**Fix**: 
- Remove unused imports/variables
- If intentionally unused, prefix with underscore: `const _loading = ...`
- Or actually use the variable (e.g., show loading indicator)

### **4.4 React Hooks Dependencies**

**Issue**: ESLint warning about missing dependencies in `useEffect`  
**Solution**: 
- If the function is stable and doesn't need to be in dependencies, add eslint-disable comment:
  ```typescript
  useEffect(() => {
    loadData()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedService])
  ```
- Or use `useCallback` to memoize functions that should be in dependencies

### **4.5 ESLint Configuration**

**Required Configuration**: Ensure `.eslintrc.cjs` exists with:
- React and TypeScript plugins
- React Hooks rules
- Unused variable rules (allowing `_` prefix)

### **4.6 Code Formatting**

**Always run**: `npm run format` before committing to ensure consistent formatting.  
**Prettier Configuration**: Uses default settings with 2-space indentation, single quotes (configurable).

### **4.7 Import Organization**

**Order of imports**:
1. React and React-related imports
2. Third-party library imports (MUI, axios, etc.)
3. Local imports (components, API clients, utilities)
4. Type imports (if using `import type`)

**Example**:
```typescript
import { useState, useEffect } from 'react'
import { Box, Typography, Select, MenuItem } from '@mui/material'
import { dashboardApi, Trace } from '../api/dashboardClient'
```

### **4.8 Build Verification Checklist**

Before committing, always run:
```bash
npm run type-check  # TypeScript compilation check
npm run lint        # ESLint check
npm run format      # Format code
npm run build       # Production build test
```

### **4.9 Common File-Specific Issues**

#### **TraceExplorer.tsx**
- Remove unused `TextField` import if not used
- Fix type comparison in `getTraceStatus` function
- Add proper types for all Select onChange handlers

#### **MonitoringDashboard.tsx**
- Type `latencyData` state properly (not `any[]`)
- Add types for Select onChange handlers

#### **EndpointTester.tsx**
- Type `response` state as `string | null` (not `any`)
- Use proper error handling with `unknown` type

#### **ModelSyncManagement.tsx**
- Use `loading` state variable in UI (show loading indicator)
- Handle async operations properly

### **4.10 API Client Patterns**

**Environment Variables**: Always use `import.meta.env.VITE_*` with fallback defaults:
```typescript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
```

**Error Handling**: Always wrap API calls in try-catch and provide user feedback.

### **4.11 Documentation**

All fixes and issues should be documented in `BUILD_FIXES.md` for future reference. This helps maintain consistency and prevents regression of fixed issues.

---

## **5. Development Workflow**

1. **Create/Modify Component**: Follow TypeScript best practices above
2. **Run Type Check**: `npm run type-check`
3. **Run Linter**: `npm run lint`
4. **Format Code**: `npm run format`
5. **Test Build**: `npm run build`
6. **Document Issues**: Update `BUILD_FIXES.md` if new issues are found
7. **Commit**: Only commit after all checks pass

---

## **6. Reference Files**

- **Build Fixes**: `admin-ui/BUILD_FIXES.md` - Comprehensive list of all fixed issues
- **ESLint Config**: `admin-ui/.eslintrc.cjs` - Linting rules and configuration
- **TypeScript Config**: `admin-ui/tsconfig.json` - TypeScript compiler options
- **Vite Config**: `admin-ui/vite.config.ts` - Build tool configuration
