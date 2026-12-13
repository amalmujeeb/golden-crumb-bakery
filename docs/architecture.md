# Architecture and database

```text
React 18 + Bootstrap 5 + Swiper + SweetAlert2
               │ JSON / cookie session
               ▼
PHP 8 REST API ─ PDO prepared statements ─ MySQL 8
       │                    │
       ├─ PHPMailer / SMTP   └─ DOMPDF invoices
```

The browser owns presentation and the basket. PHP remains authoritative for authentication, product availability, price, stock, order totals, invoices and access control. On checkout, the API locks product rows, validates each quantity, writes the order and snapshots, decrements inventory, records Cash on Delivery and creates a unique invoice number inside one transaction. Idempotency keys make retried checkout requests return the existing order.

`database.sql` defines users, categories, products, cart items, orders, order items, payments, invoices, notifications and password resets with foreign keys and unique constraints. No password or administrator account is seeded. Create an administrator through a trusted deployment process after setup; public registration always creates customers.

## API currently implemented

See [api.md](api.md). Product reads and customer authentication/order workflows are wired. Admin product/category/order/customer/report routes, account profile/password changes, email dispatch and password reset are future implementation work and are not represented as working features in the UI.
