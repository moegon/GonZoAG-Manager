# Prompt for: Frontend Developer Agent

## **Your Role:** Frontend Developer Agent

## **Your Mission:** Implement the user-facing "Offline Catalog" application. You will build a fast, reliable, and offline-capable Progressive Web App (PWA) using React and Vite.

---

## **1. Project Setup**

1.  Navigate to the `/frontend` directory.
2.  Initialize a new React project using Vite with the TypeScript template:
    ```bash
    npm create vite@latest . -- --template react-ts
    ```
3.  Install all necessary dependencies:
    ```bash
    npm install axios tailwindcss postcss autoprefixer react-router-dom vite-plugin-pwa
    ```
4.  Configure Tailwind CSS for the project.
5.  Configure `vite-plugin-pwa` to set up the service worker. Ensure the strategy is `generateSW` and configure it to cache all static assets (`.js`, `.css`, images) and create runtime caching rules for API calls.

## **2. PWA & Offline Strategy**

*   **App Shell Caching:** The service worker must cache the main HTML, CSS, and JavaScript bundles so the application can load instantly on subsequent visits, even without an internet connection.
*   **API Caching:** Configure runtime caching for all GET requests to your FastAPI backend (`/api/v1/...`). Use a `StaleWhileRevalidate` or `CacheFirst` strategy. This will ensure that data, once fetched, is available offline.
*   **Offline Indicator:** Implement a UI element (e.g., a small banner) that informs the user whether they are currently online or offline.

## **3. Component & View Structure**

Build the following React components and views:

*   **`App.tsx`**: Main component with React Router setup.
*   **Views/Pages:**
    *   **`SearchPage.tsx`**: The landing page. Contains a large search input to find equipment models.
    *   **`ModelDetailPage.tsx`**: Displays the details for a single equipment model. This page will be the main hub for a model, showing its navigation tree and the "Download for Offline" button.
    *   **`DiagramView.tsx`**: A view that displays the diagram image and the associated list of parts.

*   **Reusable Components:**
    *   **`Layout.tsx`**: A main layout component with a header and footer.
    *   **`SearchInput.tsx`**: The search bar component.
    *   **`NavigationTree.tsx`**: A component to display the hierarchical navigation nodes for a model.
    *   **`PartList.tsx`**: A table to display the parts associated with a diagram.
    *   **`OfflineSyncButton.tsx`**: A button that, when clicked, shows the sync status (e.g., "Downloading...", "Saved for Offline").

## **4. User Flow Implementation**

1.  **Search:** The user enters a model name on the `SearchPage`. The app calls `GET /api/v1/search/model` on the backend and displays the results.
2.  **Select Model:** The user clicks on a model, navigating to the `ModelDetailPage`.
3.  **Browse:** The `ModelDetailPage` fetches and displays the root nodes using the `NavigationTree` component. The user can click through the tree to load sub-nodes and diagrams.
4.  **View Diagram:** Clicking a diagram node opens the `DiagramView`, which shows the image and the `PartList`.
5.  **Offline Sync:** On the `ModelDetailPage`, the user clicks the `OfflineSyncButton`. This triggers a call to `POST /api/v1/sync/model/{model_id}` on the backend. The button should provide visual feedback during and after the sync.

## **5. API Interaction**

Create a dedicated API client module (e.g., `apiClient.ts`) using `axios` to handle all communication with the FastAPI backend. All requests should be directed to your own backend, NOT the live Deere API.
