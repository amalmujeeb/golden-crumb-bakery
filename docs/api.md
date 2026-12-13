# REST API

Base path: `/api`. JSON requests and responses unless a PDF is returned. Authentication uses a PHP session cookie with HttpOnly and SameSite=Lax. Configure `FRONTEND_URL` to the exact frontend origin.

| Method | Route | Access | Purpose |
|---|---|---|---|
| GET | `/products` | Public | Active products and category |
| POST | `/auth/register` | Public | Create customer account; password minimum 10 characters |
| POST | `/auth/login` | Public | Start customer or admin session |
| POST | `/auth/logout` | Signed in | End session |
| GET | `/auth/me` | Public | Current user or `null` |
| GET | `/profile` | Signed in | Current profile and purchase totals |
| PATCH | `/profile` | Signed in | Update name, email and phone |
| POST | `/profile/password` | Signed in | Change password after current-password verification |
| POST | `/orders` | Customer | Transactional Cash on Delivery checkout; optional `Idempotency-Key` header |
| GET | `/orders` | Customer | Own order history |
| GET | `/orders/{id}` | Owner or admin | Order and line-item details |
| PATCH | `/orders/{id}/cancel` | Customer | Cancel pending/confirmed order and restore stock |
| GET | `/invoices/{orderId}` | Owner or admin | Download order PDF |
| GET | `/admin/summary` | Admin | Dashboard metrics, recent orders and best sellers |
| GET | `/admin/orders` | Admin | All orders with customer and invoice details |
| PATCH | `/admin/orders/{id}/status` | Admin | Update fulfillment state; cancellation restores stock |
| GET | `/admin/products` | Admin | Product catalogue including disabled items |
| POST | `/admin/products` | Admin | Create product |
| PATCH | `/admin/products/{id}` | Admin | Edit product |
| DELETE | `/admin/products/{id}` | Admin | Disable product from the public catalogue |
| GET | `/admin/categories` | Admin | Active categories for product forms |
| POST | `/admin/categories` | Admin | Create category |
| PATCH | `/admin/categories/{id}` | Admin | Rename category |
| DELETE | `/admin/categories/{id}` | Admin | Disable category |
| GET | `/admin/customers` | Admin | Customer list, order counts and lifetime value |
| PATCH | `/admin/customers/{id}/active` | Admin | Activate or deactivate customer account |
| GET | `/admin/reports?period=day\|week\|month` | Admin | Sales intervals and best sellers |

Errors use `{ "error": "message" }`. Order body: `{ "items": [{"product_id": 1, "quantity": 2}], "delivery_address": "...", "contact_phone": "...", "notes": "...", "payment_method": "cash_on_delivery" }`. Prices are read from the database, never trusted from the client. Invoice ownership failures return 404 to avoid leaking another customer's order.
