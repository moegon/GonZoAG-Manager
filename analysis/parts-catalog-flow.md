# John Deere Parts Catalog Flow Analysis

Source HAR: `partscatalog.deere.com.har`

The capture traces a desktop session on `https://partscatalog.deere.com`, from initial load through equipment search, diagram navigation, part selection, and data hand-offs to dealer checkout tooling. The Deere catalog is a standalone Angular application that talks to `jdrc-services` REST endpoints and Google reCAPTCHA, with no calls into the MyDealer `ws-cdkhe` API in this particular trace.

## 1. Application Bootstrap

- **Landing sequence**: The browser first hits `http://partscatalog.deere.com/`, is redirected to HTTPS, and then to `/jdrc/`, which serves the Angular shell (app bundle, fonts, styles, Optanon consent script, etc.).
- **App configuration**: `GET /jdrc-services/v1/config/getInitialAppConfig` returns global settings the SPA relies on (analytics script URL, timeout thresholds, quick-order limits, dealer selector iframe URL, etc.).
- **Regional context**: `GET /jdrc-services/v1/settings/getBusinessRegionAndCountryCode?locale=en-US&countryCode=undefined` resolves the business region to Canada (`businessRegionId: 1155`), which drives all subsequent service calls.
- **Localization**: `GET /jdrc/assets/i18n/en-US.json` supplies the catalog’s text resources, while `GET /jdrc-services/v1/header/getHeader` and `GET /jdrc-services/v1/footer/getFooter` deliver structured content for the header/footer components rendered on the page.
- **Logging/feature flags**: `GET /jdrc-services/v1/logger/getLoggingFlag` exposes server-side logging toggles consumed by the front end.

## 2. Dealer Context & Checkout Eligibility

- **Dealer profile**: `GET /jdrc-services/v1/integration/dealer-info?locale-cd=en-US&dealer-id=731752&origin=` pulls address, contact, and redirect metadata for Nelson Motors & Equipment (dealer ID 731752).
- **Checkout enablement**: `GET /jdrc-services/v1/integration/checkout-eligibility?dealer-id=731752` returns `true`, signalling that online checkout is allowed for the dealer.
- **Cart lookup**: `GET /jdrc-services/v1/integration/carts?...` attempts to hydrate a cart using an ID handed off from an external system, but responds with 404 (likely meaning no existing saved cart). The UI proceeds with a fresh session.

## 3. Search & Validation Workflow

- **Business-region availability**: `POST /jdrc-services/v1/search/ismakeavail` posts `{ "fr": { "businessRegion": 1155 }, "locale": "en-US" }` to confirm that the requested business region is supported (response `value: true`).
- **Auto-complete**: `GET /jdrc-services/v1/search/mac?q=s680&num=9&br=0&mfId=&locale=en-US` is fired as the user types “s680” in the search bar (returning an empty array, implying no marketing auto-complete hits).
- **Model search**: `GET /jdrc-services/v1/search/model?q=s680&br=1155&locale=en-US&sr=0&er=75&mfId=null` performs the authoritative equipment search, returning 13 matches that satisfy the query.
- **reCAPTCHA compliance**: Two posts to `https://recaptcha.net/recaptcha/enterprise/reload` and `.../clr` occur as part of Google reCAPTCHA Enterprise enforcement. Requests carry opaque payloads; responses are token exchanges that enable the search endpoints to proceed.

## 4. Diagram Navigation & Page Assembly

- **Navigation tree**: `POST /jdrc-services/v1/navigation/p/getChildren` with body `{ "eq": "15850", "fr": { ... }, "vm": "p" }` loads chapter-level navigation nodes for the selected combine (equipment reference 15850).
- **Side-by-side page**: `POST /jdrc-services/v1/sidebyside/sidebysidePage` fetches the pictorial page metadata, including illustration ID, part list, and encoded PNG image data used to render the exploded diagram.
- **Sibling navigation**: `POST /jdrc-services/v1/sidebyside/pageSiblings` retrieves surrounding chapters and sections for the breadcrumb/next-previous controls.
- **Diagram imagery**: `POST /jdrc-services/v1/image/getImage` requests the high-resolution image for illustration `iid=256672`, returning a base64 PNG string the UI decodes into the drawing overlay.

## 5. Part Detail & Pricing Retrieval

- **Parts for checkout**: `POST /jdrc-services/v1/integration/parts` submits a JSON body with `dealer-id`, `locale`, and a `part-list` of 19 part numbers. The service responds with pricing, availability, substitution flags, and package weights for each part—information needed to stage the “Send to Dealer” or “Add to Cart” operations.
- **Alternate checks**: `POST /jdrc-services/v1/partdetail/hasAlternate` batches dozens of internal part IDs to determine whether alternates exist. The response is a list of `{ "label": "<partId>", "value": "false" }` entries, indicating none of the requested parts have alternates.
- **Quick part info**: `POST /jdrc-services/v1/cart/getPartsInfo` with `{ "pns": ["AXE21635"], "locale": "en-US" }` returns formatted part details for the quick-add widget.
- **Attachments probe**: Multiple `GET /jdrc-services/v1/search/hasPartAttachments?pn=<part>&br=1155&locale=en-US` calls confirm whether supporting documents exist for specific part numbers (all responses `hasAttachment: false`).

## 6. Error & Fallback Behavior

- `GET /jdrc-services/v1/integration/carts` (404) and `GET /jdrc/assets/images/HeroImages/HeroImage_CA.png` (404) demonstrate how the SPA handles missing resources gracefully—no workflow breaks were observed.
- When recaptcha tokens expire or need refreshing, the app re-hits the `/reload` and `/clr` endpoints automatically before resuming API activity.

## 7. Mutating Calls Observed

1. `POST /jdrc-services/v1/config/getInitialAppConfig` — none (GET only). Mutating interactions captured include:
   - `POST /jdrc-services/v1/search/ismakeavail` — region availability check (body contains businessRegion).
   - `POST https://recaptcha.net/recaptcha/enterprise/reload` and `/clr` — reCAPTCHA token lifecycle.
   - `POST /jdrc-services/v1/navigation/p/getChildren`, `/sidebyside/sidebysidePage`, `/sidebyside/pageSiblings` — navigation context payloads.
   - `POST /jdrc-services/v1/integration/parts` — part pricing/availability for a list of part numbers.
   - `POST /jdrc-services/v1/partdetail/hasAlternate` — part relationship checks.
   - `POST /jdrc-services/v1/cart/getPartsInfo` — quick part lookup.
   - `POST /jdrc-services/v1/image/getImage` — diagram rasterization request.

All POSTs respond synchronously with JSON payloads (or base64 image data) and no session cookies beyond standard Angular tokens; the app relies on the region/dealer context established earlier.

## 8. Rendering & Client Behavior

- The Angular UI defers template rendering until configuration, localization, and dealer data finish loading. Header and footer JSON responses map directly to components in the layout.
- Side-by-side diagrams assemble from a combination of navigation JSON, illustration metadata, and the base64 image. Callouts and part tables are generated client-side from the `sidebysidePage` response.
- When the user selects a part row, the app cross-references pricing (`integration/parts`), alternates (`partdetail/hasAlternate`), and attachments (`hasPartAttachments`) before enabling add-to-cart buttons.

## 9. FastAPI Emulation Tips

- Group routes under namespaces to mirror Deere’s structure (`/jdrc-services/v1/config`, `/settings`, `/integration`, `/search`, `/navigation`, `/sidebyside`, `/partdetail`, `/cart`, `/image`).
- Preserve response schemas, especially nested structures (e.g., `sidebysidePage` includes `navItems`, `catKey`, `image`, and `partOps`).
- Handle base64 imagery and large arrays efficiently—streaming responses may be preferable when emulating.
- ReCAPTCHA endpoints live under Google domains; in a test harness you can stub them with deterministic tokens or disable the calls when simulating the UI.

---
This HAR illustrates the Deere catalog in standalone mode: from bootstrap, through search, to part detail retrieval. Capturing further actions such as “Send to Dealer,” “Add to Cart,” or checkout submission would uncover additional integration endpoints (e.g., MyDealer or e-commerce gateways) if they’re triggered from the catalog.
