# API Request Examples (Days 23-27)

Start the web app first:

```bash
python web_app.py
```

Base address: `http://127.0.0.1:5000`

Try each request in **Postman**. Save them in a Postman collection called **Store API**.

For **POST** and **PATCH** requests in Postman: open the **Body** tab → choose **raw** → choose **JSON** → type the JSON.

> POST and PATCH requests **change the data files**. Keep a copy of the `data` folder if you want to go back to the starting data.

## Log in first (Day 27)

`GET /health`, `GET /products`, and `GET /products/<code>` are public. **All the other requests need a login**, and every **POST** and **PATCH** also needs a **CSRF token**.

First, create an account in the browser: http://127.0.0.1:5000/login. Then use the same username and password in Postman.

| Step | Request | What to send | Status |
|---|---|---|---|
| 1 | `GET /csrf-token` | | 200 OK. Copy the token |
| 2 | `POST /login` | Body → **x-www-form-urlencoded**: `username`, `password`, `csrf_token` | 200 OK (Postman follows the redirect and shows the shop page) |
| 3 | `GET /csrf-token` | | 200 OK. Copy the **new** token (login starts a new session) |
| 4 | Any POST or PATCH below | **Headers** tab: Key `X-CSRFToken`, Value: the new token | As shown in the tables |

Without these steps:

| Situation | Status | Response body |
|---|---|---|
| Not logged in | 401 UNAUTHORIZED | `{"error": "Please log in first."}` |
| Logged in, but no `X-CSRFToken` header | 400 BAD REQUEST | `{"error": "The CSRF token is missing."}` |
| Logged in, with the token from **before** the login | 400 BAD REQUEST | `{"error": "The CSRF session token is missing."}` or `{"error": "The CSRF tokens do not match."}` |

> A token works for **1 hour**. After that, send `GET /csrf-token` again.
> To log out: `POST /logout`, with the `X-CSRFToken` header.

## Products: read (GET)

| # | Request | Status | Response body |
|---|---|---|---|
| 1 | `GET /health` | 200 OK | `{"status": "ok"}` |
| 2 | `GET /products` | 200 OK | Page 1: up to 5 products, with `page`, `per_page`, `total` |
| 3 | `GET /products?page=2&per_page=2` | 200 OK | Products 3 and 4 |
| 4 | `GET /products?page=10` | 200 OK | `"products": []` (no products on that page) |
| 5 | `GET /products?page=0` | 400 BAD REQUEST | `{"error": "page must be 1 or more."}` |
| 6 | `GET /products?category=Accessories` | 200 OK | Only accessories |
| 7 | `GET /products/PR102` | 200 OK | One product (Mouse) |
| 8 | `GET /products/ZZ999` | 404 NOT FOUND | `{"error": "Product not found."}` |

### Example: `GET /products?page=1&per_page=2`

```json
{
  "page": 1,
  "per_page": 2,
  "products": [
    {"category": "Electronics", "code": "PR101", "name": "Laptop", "price": 55000, "stock": 10},
    {"category": "Accessories", "code": "PR102", "name": "Mouse", "price": 500, "stock": 50}
  ],
  "total": 5
}
```

## Products: create (POST)

| # | Request body | Status | Response body |
|---|---|---|---|
| 9 | `{"code": "PR110", "name": "Tablet", "price": 15000, "stock": 5, "category": "Electronics"}` | 201 CREATED | The new product |
| 10 | Same again | 409 CONFLICT | `{"error": "Product code already exists."}` |
| 11 | `{"code": "PR111", "name": "Tablet", "stock": 5}` | 400 BAD REQUEST | `{"error": "Missing field: price"}` |
| 12 | `{"code": "PR111", "name": "Tablet", "price": "abc", "stock": 5}` | 400 BAD REQUEST | `{"error": "price must be a number."}` |
| 13 | `{"code": "PR111", "name": "Tablet", "price": 100, "stock": true}` | 400 BAD REQUEST | `{"error": "stock must be a whole number."}` |
| 14 | `{"code": "PR111", "name": "Tablet", "price": 100, "stock": 5, "colour": "black"}` | 400 BAD REQUEST | `{"error": "Field not allowed: colour"}` |
| 15 | `{"code": "PR111", "name": "Tablet", "price": -5, "stock": 5}` | 400 BAD REQUEST | `{"error": "Price must be greater than zero."}` |
| 16 | Body is not JSON (for example `hello`) | 400 BAD REQUEST | `{"error": "Request body must be a JSON object."}` |

All requests: `POST /products`

## Products: update (PATCH)

| # | Request | Body | Status | Response body |
|---|---|---|---|---|
| 17 | `PATCH /products/PR102` | `{"price": 550}` | 200 OK | Mouse with price 550 (other fields unchanged) |
| 18 | `PATCH /products/PR102` | `{"stock": 999}` | 400 BAD REQUEST | `{"error": "Field not allowed: stock"}` |
| 19 | `PATCH /products/PR102` | `{"name": ""}` | 400 BAD REQUEST | `{"error": "Product name cannot be empty."}` |
| 20 | `PATCH /products/PR102` | `{}` | 400 BAD REQUEST | `{"error": "No fields to update."}` |
| 21 | `PATCH /products/ZZ999` | `{"price": 550}` | 404 NOT FOUND | `{"error": "Product not found."}` |
| 22 | `DELETE /products/PR102` | (none) | 405 METHOD NOT ALLOWED | Flask's own HTML page (no DELETE route) |

## Suppliers and customers

| # | Request | Body | Status |
|---|---|---|---|
| 23 | `GET /suppliers` | (none) | 200 OK |
| 24 | `GET /suppliers/SUP01` | (none) | 200 OK |
| 25 | `POST /suppliers` | `{"code": "SUP03", "name": "Cable Mart", "phone": "9988776655"}` | 201 CREATED |
| 26 | `POST /suppliers` | Same again | 409 CONFLICT |
| 27 | `GET /customers` | (none) | 200 OK |
| 28 | `GET /customers/CUS01` | (none) | 200 OK |
| 29 | `POST /customers` | `{"code": "CUS03", "name": "Neha Singh", "phone": "9000033333"}` | 201 CREATED |
| 30 | `POST /customers` | `{"code": "CUS04", "name": "Amit"}` | 400 BAD REQUEST (`Missing field: phone`) |
| 31 | `GET /customers/ZZ999` | (none) | 404 NOT FOUND (`Customer not found.`) |

## What to check in Postman

- The **status code** (top right)
- The **Body** tab: the JSON data
- After a POST or PATCH: send a **GET** for the same product to check the change was saved

## Orders and stock (Day 25)

Run these **in order**. Starting stock: PR101 Laptop **10**, PR102 Mouse **50**.

After each step, send `GET /products/PR101` and `GET /products/PR102` to **check the stock**.

| # | Request | Body | Status | What happens |
|---|---|---|---|---|
| 32 | `POST /stock-receipts` | `{"code": "PR101", "quantity": 5}` | 200 OK | Laptop stock: 10 → **15** |
| 33 | `POST /stock-receipts` | `{"code": "PR101", "quantity": 0}` | 400 BAD REQUEST | Stock unchanged |
| 34 | `POST /orders` | (none) | 201 CREATED | New draft order **D1001** (use the ID shown in the response) |
| 35 | `POST /orders/D1001/items` | `{"code": "PR102", "quantity": 2}` | 201 CREATED | Price **500.00** comes from the catalog |
| 36 | `POST /orders/D1001/items` | `{"code": "PR101", "quantity": 1, "price": 1}` | 400 BAD REQUEST | `Field not allowed: price` |
| 37 | `POST /orders/D1001/items` | `{"code": "PR101", "quantity": 1}` | 201 CREATED | Order total **56000.00** |
| 38 | `GET /orders/D1001` | (none) | 200 OK | Status **Draft**. Stock is **not** reduced yet |
| 39 | `POST /orders/D1001/confirm` | (none) | 200 OK | Status **Confirmed**. Laptop 15 → **14**, Mouse 50 → **48** |
| 40 | `POST /orders/D1001/confirm` | (none) | 409 CONFLICT | **Repeated action:** stock reduced only **once** |
| 41 | `POST /orders/D1001/items` | `{"code": "PR102", "quantity": 1}` | 409 CONFLICT | Items can only be added to draft orders |
| 42 | `POST /orders/D1001/cancel` | (none) | 200 OK | Status **Cancelled**. Laptop → **15**, Mouse → **50** |
| 43 | `POST /orders/D1001/cancel` | (none) | 409 CONFLICT | **Repeated action:** stock given back only **once** |
| 44 | `POST /orders` | (none) | 201 CREATED | New draft order **D1002** |
| 45 | `POST /orders/D1002/items` | `{"code": "PR102", "quantity": 2}` | 201 CREATED | |
| 46 | `POST /orders/D1002/items` | `{"code": "PR101", "quantity": 99}` | 201 CREATED | Allowed in a draft (stock is checked when confirming) |
| 47 | `POST /orders/D1002/confirm` | (none) | 400 BAD REQUEST | `PR101: Only 15 units are available.` **No** stock changed, not even the Mouse |
| 48 | `GET /orders/D1002/confirm` | (none) | 405 METHOD NOT ALLOWED | GET only reads; confirming needs POST |
| 49 | `GET /orders/D9999` | (none) | 404 NOT FOUND | `Order not found.` |

