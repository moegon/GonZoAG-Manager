# MyDealer Web Flow Analysis

This document summarizes the behavior captured in `mydealer-04.intellidealer.com.har`, focusing on how the Angular single-page application loads, which REST endpoints are triggered, and how user interactions such as authentication and cart actions are handled.

## 1. High-Level Application Stack

- **Frontend shell**: Served from `https://mydealer-04.intellidealer.com/mydealer/`. The HTML bootstraps AngularJS (`angular.min.c2ad694b.js`) and pulls additional modules, templates, and styles.
- **Single-page application**: Angular UI-Router loads HTML partials under `/mydealer/app/scripts/modules/...`. Templates are fetched lazily as routes activate (e.g., `core/views/login.*.html`, `shopping-cart/views/shopping-cart.*.html`).
- **Backend API**: Hosted on `https://mydealer-04.intellidealer.com:18080/ws-cdkhe`. All meaningful data is retrieved from this REST surface. Responses are JSON unless retrieving binary assets (e.g., background images).
- **3rd-party integrations**: Google Analytics (global + dealer UA IDs) and Google Maps API key retrieval.

## 2. Page Initialization Timeline

1. **Document load**: `GET /mydealer/` delivers the HTML shell with CSS/JS references and an inline loading screen.
2. **Static assets**: Browser downloads cached CSS, fonts, jQuery, Angular, and custom bundles (e.g., `app/main-min.b0c06f88.js`).
3. **Template fetch**: Angular requests `login.596ea538.html`, the template used in the root view.
4. **Public configuration calls**:
   - `GET /rest/dealership/publicDetails?libraryName=PFWF0111`: Branding, theme colors, and admin contacts.
   - `GET /rest/locale/publicLocaleData?group=mydealer.ui,enum,exception.usage&library=PFWF0111`: Localization strings for unauthenticated screens.
   - `GET /rest/public/version`: Build metadata for the service.
   - `GET /rest/memos/publicCustomizedMessages?libraryName=PFWF0111`: Public memo text displayed on login.
   - `GET /rest/googleAnalytics/cdkTrackingId?applicationType=MYDEALER`: Shared GA measurement ID.
   - `GET /rest/googleAnalytics/dealerTrackingId?applicationType=MYDEALER&library=PFWF0111`: Dealer-specific UA property.
   - `POST /rest/googleAnalytics/blockedService?applicationType=MYDEALER&library=PFWF0111&userId=`: GA availability ping (empty payload, no body).
   - `GET /rest/public/multimedia/getMultiMediaStream?...`: Retrieves the login background image.

> Rendering note: The login view is populated only after Angular resolves the configuration calls; the memo text, background, and localized strings are injected into the template.

## 3. Authentication Flow

1. **Credentials submission**:
   - `POST /ws-cdkhe/login`
   - Request body: `{ "username": "shopnelson", "password": "m0s3s9aq+", "library": "PFWF0111", "system": "MD" }`
   - Response includes password-expiry metadata and maintenance-state flags. No session cookie is visible; the application uses headers (likely `PPU`) returned in every subsequent response.

2. **Post-login bootstrap**:
   After a successful login, the SPA transitions to the dashboard view. Angular issues a batch of authenticated requests to assemble user state:

   - Contact identity and entitlements: `/rest/contacts/assignedContacts`, `/rest/security/customerContactSecurity`, `/rest/security/featureList`, `/rest/security/isIREnabled`, `/rest/security/assignedMyDealerContact`.
   - Dealership context: `/rest/dealership/dealerContactInformation`, `/rest/dealership/dealerBranchSettings`, `/rest/dealership/dealerDivisionSettings`.
   - Localization expansion: `/rest/locale/localeData?group=...` (larger bundle than public call).
   - Custom memos and dealership links: `/rest/memos/myDealerCustomizedMessages`, `/rest/dealershiplinks/myDealerDealershipLinks`, `/rest/dealershiplinks/myDealerTermsAndConditionsLinks`.
   - Location scoping: `/rest/security/assignedMyDealerLocations?publicMode=false&userLocation=`.
   - Dashboard tiles: `/rest/news/dealershipNewsList`, `/rest/alerthistory/myDealerAlertHistorySinceLastLogin`, `/rest/parthistory/assignedMyDealerTopPartPurchases`, `/rest/cart?defaultLocation=01`, `/rest/customeraccounts/assignedCustomerAccount?accountNumber=*ALL`.
   - Supporting configuration: `/rest/configuration/division1`, `/rest/googleApi/apiKey`, `/rest/jsonValue/getFirst?jsonValueKey=AUTHORIZE_DOT_NET_PROPERTIES`, `/rest/customeraragencies/assignedPaymentAgencies`, `/rest/customeraragencies/achPaymentAgencies`.

3. **Template activation**:
   - Dashboard layout and navigation templates load (`navigation.*.html`, `dashboard.*.html`, `cdk-carousel.*.html`, etc.). These partials render once their respective data promises resolve.

## 4. Shopping Cart Interaction

- **Initial cart fetch**: `/rest/cart?defaultLocation=01` returns an empty cart structure (reference number, totals, placeholders for four units).
- **Add part flow**:
  1. User action triggers `POST /rest/cart/addPartToShoppingCart?defaultLocation=01&partNumber=RE504836&quantity=1&unit=0`.
  2. Response echoes `{"items":[]}` (the HAR shows no validation errors; presumably the cart updates client-side using follow-up fetch).
  3. Angular refreshes cart summary via `GET /rest/cart?defaultLocation=01`.
- **Order history view**: Templates for shopping cart and tabs are requested and the following data endpoints hydrate the UI:
  - `/rest/onlinepartsorders/assignedOnlineOrders?...`
  - `/rest/onlinepartsorders/allAssignedOnlineOrderDetailsByPage?...`

## 5. Equipment and Account Views

- **Equipment listing**: `GET /rest/equipment/assignedEquipment?keywords=&page=0&size=10&sort=description,asc` (empty result set in this capture).
- **Invoice history filters**: `GET /rest/invoicehistory/myDealerInvoiceListingSearchValues` supplies enumerations for the invoices UI.
- **Historical invoices**: `GET /rest/invoicehistory/assignedHistoricalInvoices?...` returns paginated billing records.
- **Templates**: Angular fetches related partials (`my-equipment.*.html`, `invoices.*.html`, `cdk-datepicker.*.html`).

## 6. Rendering Observations

- Angular uses promise chaining to ensure data arrives before templates display content; most templates reference controllers tied to the `/rest/...` endpoints listed above.
- Memo content reuses the same endpoint in both public and authenticated contexts, indicating shared messaging.
- Empty arrays (e.g., alerts, news) still trigger template renders, suggesting the UI gracefully handles missing data.
- The Google Maps key retrieval precedes any calls to third-party map scripts, implying conditional map usage in downstream routes.

## 7. Form Submissions and Mutations

Only two mutating requests appear in the HAR capture:

1. `POST /ws-cdkhe/login` — Authentication payload.
2. `POST /rest/cart/addPartToShoppingCart` — Adds a part to the cart (query-string encoded parameters). No evidence of form-urlencoded payloads; the SPA uses JSON or empty POST bodies.

No checkout or profile update flows were executed during capture, so additional POST/PUT endpoints may exist outside this sample.

## 8. Suggested FastAPI Modeling

When backfilling or simulating this service, group routes by domain to mirror the observed structure:

- `/dealership`: public details, contact info, branch settings, terms/links.
- `/locale`: localization bundles.
- `/security`: authentication, feature flags, contact security, location entitlements.
- `/memos`: public and authenticated memo retrieval.
- `/cart`: cart snapshot and part mutations.
- `/onlinepartsorders`: order headers/details.
- `/equipment`, `/invoicehistory`, `/parthistory`, `/customeraccounts`: domain-specific data feeds.
- `/googleAnalytics` and `/googleApi`: integration-specific settings.

Ensure responses preserve field names and pagination envelopes observed in the HAR (e.g., Spring Data pagination objects with `content`, `pageable`, `totalPages`, etc.).

---
This review covers only the interactions captured during login, dashboard load, and a single cart addition. Capturing additional workflows (checkout, service requests, profile updates) will expose more endpoints and mutation patterns.
