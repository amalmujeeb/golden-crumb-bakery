# Golden Crumb Online Bakery

React and PHP REST API starter for the Golden Crumb bakery management system. The workspace began empty; this repository now contains the application foundation, normalized MySQL schema, API setup, and project documentation.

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

The React application uses Bootstrap 5, React Router, Swiper and SweetAlert2. PHP exposes product listing, registration, login/logout, current-user, checkout and order-history endpoints. Checkout uses a database transaction, validates stock, decrements inventory and creates an invoice record. Invoice routes are role checked; PDF generation uses DOMPDF when installed by Composer.

Email delivery is configured through PHPMailer and environment variables. SMTP is optional in local development; failures are logged server-side and do not undo a committed order.

See `docs/` for API, architecture, component integration, team contribution and integration test plans. No Git remote, member identities, SMTP credentials or third-party package installation were supplied, so no push, real email delivery or deployment is claimed.
