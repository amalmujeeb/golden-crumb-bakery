# REST API

Base path: `/api`. JSON requests and responses unless a PDF is returned. Authentication uses a PHP session cookie with HttpOnly and SameSite=Lax. Configure `FRONTEND_URL` to the exact frontend origin.

| Method | Route | Access | Purpose |
|---|---|---|---|
| GET | `/products` | Public | Active products and category |
| POST | `/auth/register` | Public | Create customer account; password minimum 10 characters |
| POST | `/auth/login` | Public | Start customer or admin session |
| POST | `/auth/logout` | Signed in | End session |
| GET | `/auth/me` | Public | Current user or `null` |
| POST | `/orders` | Customer | Transactional Cash on Delivery checkout; optional `Idempotency-Key` header |
| GET | `/orders` | Customer | Own order history |
| GET | `/invoices/{orderId}` | Owner or admin | Download order PDF |

Errors use `{ "error": "message" }`. Order body: `{ "items": [{"product_id": 1, "quantity": 2}], "delivery_address": "...", "contact_phone": "...", "notes": "...", "payment_method": "cash_on_delivery" }`. Prices are read from the database, never trusted from the client. Invoice ownership failures return 404 to avoid leaking another customer's order.
