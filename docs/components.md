# OTS component integration

Versions are selected in `frontend/package.json`: Bootstrap 5.3, React 18, Swiper 12.1, SweetAlert2 11.15, React Router 7.18, Axios 1.7 and Vite 6. Backend dependencies are Composer constrained: DOMPDF 3.1, PHPMailer 7.5 and phpdotenv 5.6. `composer.lock` and `package-lock.json` pin the resolved versions for reproducible installs.

- **Bootstrap 5** supplies the responsive navbar, containers, grid, buttons, forms, table and utilities. Custom brand styles live in `frontend/src/style.css`.
- **React** is the primary UI, using reusable product/order views and hooks for catalogue, account and basket state. Axios talks to the PHP API.
- **Swiper** renders the live product response with touch, arrows, pagination, autoplay and responsive slides.
- **SweetAlert2** handles login, add-to-basket, remove confirmation, checkout input, success and API error messages.
- **DOMPDF** renders protected PDF invoices from database order snapshots; no static sample is used.
- **PHPMailer** sends HTML notifications for registration, orders, order updates and cancellations. Order confirmation includes a DOMPDF invoice attachment. Delivery requires valid SMTP host and app password settings in `.env`.

No AOS, Tailwind, Material UI or additional UI framework is used.
