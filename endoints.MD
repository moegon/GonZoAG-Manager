## Login UI Elements
- Username field: `input#username` (`ng-model="user.username"`, maxlength 10, XPath `/html/body/div[1]/div[3]/div[2]/div[2]/div/div[2]/div[1]/input[1]`).
- Password field: `input#password` (`ng-model="user.password"`, maxlength 128, XPath `/html/body/div[1]/div[3]/div[2]/div[2]/div/div[2]/div[1]/input[2]`).
- Submit button: `button[ng-click="submit()"]` (class `btn btn-primary btn-block`, XPath `/html/body/div[1]/div[3]/div[2]/div[2]/div/div[2]/div[2]/button`).
- Captured credentials: `shopnelson` / `m0s3s9aq+`.

## API Host
- Authenticated services resolve under `https://mydealer-04.intellidealer.com:18080/ws-cdkhe`.

## Public API Calls (pre-login)
- GET `/rest/dealership/publicDetails?libraryName=PFWF0111` — dealership branding, library ID, theme, admin email.
- GET `/rest/locale/publicLocaleData?group=mydealer.ui,enum,exception.usage&library=PFWF0111` — localized UI strings used on the login experience.
- GET `/rest/public/version` — service build metadata (app name, version, build timestamp).
- GET `/rest/memos/publicCustomizedMessages?libraryName=PFWF0111` — public-facing memo text for the login page.
- GET `/rest/googleAnalytics/cdkTrackingId?applicationType=MYDEALER` — global Google Analytics measurement ID.
- GET `/rest/googleAnalytics/dealerTrackingId?applicationType=MYDEALER&library=PFWF0111` — dealer-specific Google Analytics UA property.
- POST `/rest/googleAnalytics/blockedService?applicationType=MYDEALER&library=PFWF0111&userId=` — records GA service availability (empty response body).
- GET `/rest/public/multimedia/getMultiMediaStream?multimediaPath=%2FLANSAIMG_111%2FMyDealer-bg.jpg&fileType=WEB_CONFIG&imageType=BACKGROUNDIMAGE&library=PFWF0111` — background image returned as binary stream.
- POST `/login` — JSON payload `{"username","password","library","system"}` authenticates the user; response contains password expiry status.

## Authenticated API Calls (post-login session)
- GET `/rest/contacts/assignedContacts` — primary contact record for the authenticated account.
- GET `/rest/security/customerContactSecurity` — Boolean flags describing feature entitlements for the contact.
- GET `/rest/security/featureList` — licensed feature codes with install and expiry dates.
- GET `/rest/security/isIREnabled` — indicates whether IR integration is enabled.
- GET `/rest/customerAlertReceiver/myDealerCustomerAlert` — alert receiver configuration (empty in capture).
- GET `/rest/dealershiplinks/myDealerDealershipLinks` — curated dealership links and menu items.
- GET `/rest/dealershiplinks/myDealerTermsAndConditionsLinks` — dealership terms and conditions URLs (empty result in capture).
- GET `/rest/dealership/dealerContactInformation` — dealership phone numbers and notification email targets.
- GET `/rest/locale/localeData?group=mydealer.ui,enum,exception.usage` — extended localization bundle post-authentication.
- GET `/rest/dealership/dealershipContactTypes` — list of contact type codes exposed in the UI search filters.
- GET `/rest/memos/myDealerCustomizedMessages` — authenticated memo content (mirrors public login memo).
- GET `/rest/security/assignedMyDealerLocations?publicMode=false&userLocation=` — authorized branch list with geo coordinates and default location flag.
- GET `/rest/news/dealershipNewsList?page=0&size=99&sort=timestamp,desc` — paged news feed results.
- GET `/rest/alerthistory/myDealerAlertHistorySinceLastLogin?page=0&size=99&sort=alertHistoryId.date,desc` — recent alert history.
- GET `/rest/customeraccounts/assignedCustomerAccount?accountNumber=*ALL` — AR aging summary for the customer account.
- GET `/rest/parthistory/assignedMyDealerTopPartPurchases` — top purchased parts with quantities.
- GET `/rest/dealership/dealerBranchSettings?company=01&division=01&location=01` — branch-level branding and contact settings.
- GET `/rest/googleApi/apiKey` — Google Maps API key returned in plain text.
- GET `/rest/cart?defaultLocation=01` — current shopping cart snapshot (items, totals, reference number).
- POST `/rest/cart/addPartToShoppingCart?defaultLocation=01&partNumber=RE504836&quantity=1&unit=0` — adds a part line to the cart (response lists affected items).
- GET `/rest/onlinepartsorders/assignedOnlineOrders?historicalOrders=false&keywords=&page=0&size=10&sort=dateOpened,desc` — header-level online order history.
- GET `/rest/onlinepartsorders/allAssignedOnlineOrderDetailsByPage?company=&division=&location=&page=0&referenceNumber=&size=10&sort=partNumber,asc` — online order detail lines with part availability and pricing.
- GET `/rest/equipment/assignedEquipment?keywords=&page=0&size=10&sort=description,asc` — equipment inventory tied to the account.
- GET `/rest/invoicehistory/myDealerInvoiceListingSearchValues` — enumerations for invoice history filters.
- GET `/rest/customeraragencies/assignedPaymentAgencies` — default payment agency configuration (e.g., Shopify, TwoCP flags).
- GET `/rest/customeraragencies/achPaymentAgencies` — ACH enablement flags for the customer.
- GET `/rest/jsonValue/getFirst?jsonValueKey=AUTHORIZE_DOT_NET_PROPERTIES` — retrieves stored payment gateway configuration (response empty in capture).
- GET `/rest/security/assignedMyDealerContact` — full contact profile for the logged-in user.
- GET `/rest/configuration/division1?company=01&division=01&location=01` — division-level configuration including module month-end dates.
- GET `/rest/dealership/dealerDivisionSettings?company=01&division=01` — division defaults such as public user and ACH batch location.
- GET `/rest/invoicehistory/assignedHistoricalInvoices?keywords=&page=0&size=10&sort=dateInvoiced,desc` — paginated invoice history with amounts and order references.

## Third-Party Calls
- GET `https://maps.googleapis.com/maps/api/mapsjs/gen_204?csp_test=true` — Google Maps loader diagnostics invoked when the Maps JS API key is injected.