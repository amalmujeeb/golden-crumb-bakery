# Integration test plan

Run after installing dependencies and applying `database.sql`. Record the actual result and pass/fail in the last columns during execution. No tests are marked as passed before execution.

| ID | Scenario / test input | Expected result | Actual result | Status |
|---|---|---|---|---|
| B-01 | Open storefront at desktop, tablet and mobile widths | Navigation, grids and controls remain usable | Not run | Not run |
| B-02 | Submit checkout form with missing address or phone | Clear validation feedback; no order created | Not run | Not run |
| R-01 | Load catalogue with API available and unavailable | Products render; unavailable API shows error state | Not run | Not run |
| R-02 | Add product, change quantity, refresh | Basket updates and persists | Not run | Not run |
| R-03 | Register with invalid email / short password | Server rejects with validation response | Not run | Not run |
| R-04 | Login, inspect `/auth/me`, logout | Session lifecycle returns expected account states | Not run | Not run |
| S-01 | Load catalogue and swipe/navigate slides | Live product data, arrows and pagination work | Not run | Not run |
| S-02 | Resize viewport and wait for autoplay | Breakpoints and autoplay work without layout overflow | Not run | Not run |
| A-01 | Add available / sold out product | Success or stock-specific SweetAlert2 response | Not run | Not run |
| A-02 | Remove basket item and cancel confirmation | Item is removed only after confirmation | Not run | Not run |
| A-03 | Submit checkout with invalid and valid details | Validation error or backend-confirmed order alert | Not run | Not run |
| D-01 | Place order with multiple products and download invoice | PDF contents match customer, lines and persisted totals | Not run | Not run |
| D-02 | Request another customer's invoice | 404 with no invoice data disclosed | Not run | Not run |
| D-03 | Check invoice number under simultaneous checkout requests | Unique invoice number per committed order | Not run | Not run |
| C-01 | Checkout two units with one unit in stock | Transaction rolls back; stock and order remain unchanged | Not run | Not run |
| C-02 | Repeat checkout with same idempotency key | Exactly one order/invoice is created | Not run | Not run |
| C-03 | Inspect admin role access and product/order controls | Admin routes require admin role | Admin CRUD routes not implemented | Not run |
