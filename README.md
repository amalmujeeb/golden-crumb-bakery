# Golden Crumb Online Bakery

React and PHP REST API for the Golden Crumb bakery management system.

## Requirements

- PHP 8.1+ with PDO MySQL
- MySQL 8+
- Node.js 20+
- Composer 2

## Setup

1. Create a MySQL database and import `database.sql`.
2. Copy `.env.example` to `.env` and set database and SMTP values. Never commit `.env`.
3. In `backend/`, run `composer install` and start the API with `php -S localhost:8000 -t public`.
4. In `frontend/`, run `npm install`, then `npm run dev`.
5. Set `VITE_API_URL=http://localhost:8000/api` in `frontend/.env.local`.
6. Create an administrator using the CLI command in `docs/installation.md`.

## Current implementation

The React application uses Bootstrap 5, React Router, Swiper and SweetAlert2. Customers can register, browse and filter 17 live bakery products, inspect product details, manage a basket, place Cash on Delivery orders, manage their profile and password, view order history and download invoices. Admins have a role-protected dashboard for sales statistics, order status changes, product and category management, reports and customer account activation. Checkout uses a database transaction, validates stock, decrements inventory and creates an invoice record. Invoice routes are role checked; PDF generation uses DOMPDF.

PHPMailer notification workflows are implemented for customer registration, order placement (with invoice PDF), order status updates and customer cancellations. The local `.env` still needs an SMTP host and app password before emails can be delivered; failures are stored in the notifications table and do not undo an order.

## Demo customer logins

These five sample accounts are included for local demonstrations. They use reserved `.test` email addresses, so they cannot receive mail. The shared demo password is `DemoCustomer2026!`.

| Customer | Login email |
|---|---|
| Ayesha Nizam | `ayesha.nizam@example.test` |
| Kasun Silva | `kasun.silva@example.test` |
| Nadeesha Perera | `nadeesha.perera@example.test` |
| Maya Fernando | `maya.fernando@example.test` |
| Rifka Majeed | `rifka.majeed@example.test` |

Admin accounts are not seeded with a public default password. Create the admin locally using `docs/installation.md`; this keeps an admin password out of the public repository.

See `docs/` for API, architecture, component integration, team contribution and integration test plans. GitHub member identities and SMTP credentials were not supplied; no email delivery is claimed.

## OTS group presentation and evidence

- `docs/Golden_Crumb_OTS_Group_Presentation_FINAL_20261214_v4.pptx` — eight-slide deck, two slides per component owner, final module interaction diagram; Dompdf demo explains the customer UI path.
- `docs/Golden_Crumb_OTS_Group_Presentation_FINAL_20261214_v4.docx` — system overview and OTS explanations, risks, speaker split, evidence instructions and final-page module interaction diagram.
- `docs/Golden_Crumb_OTS_Integration_Test_Cases_FINAL_20261214_v4.xlsx` — five frontend-driven test cases per component, plus combined frontend integration cases, actual results, screenshot paths, honest pending statuses and defect report. Dompdf invoice download cases start at the customer order-history screen.
- `docs/evidence/` — screenshots captured from the running frontend for Bootstrap, Swiper and SweetAlert2 flows, plus the signed-out order gate. The synthetic Dompdf PDF only demonstrates backend rendering; real invoice UI download remains pending until there is a demo order.
