# OTS component integration

Versions are selected in `frontend/package.json`: Bootstrap 5.3, React 18, Swiper 11, SweetAlert2 11.15, React Router 6 and Axios 1.7. Backend dependencies are Composer constrained: DOMPDF 3.1, PHPMailer 6.9 and phpdotenv 5.6. Resolve and commit a Composer lockfile and npm lockfile during dependency installation for reproducible builds.

- **Bootstrap 5** supplies the responsive navbar, containers, grid, buttons, forms, table and utilities. Custom brand styles live in `frontend/src/style.css`.
- **React** is the primary UI, using reusable product/order views and hooks for catalogue, account and basket state. Axios talks to the PHP API.
- **Swiper** renders the live product response with touch, arrows, pagination, autoplay and responsive slides.
- **SweetAlert2** handles login, add-to-basket, remove confirmation, checkout input, success and API error messages.
- **DOMPDF** renders protected PDF invoices from database order snapshots; no static sample is used.
- **PHPMailer** is installed and SMTP configured through environment variables, but notification templates and event dispatch still need implementing.

No AOS, Tailwind, Material UI or additional UI framework is used.
