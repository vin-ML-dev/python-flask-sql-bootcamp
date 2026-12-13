# API Request Examples (Day 23)

Start the web app first:

```bash
python web_app.py
```

Base address: `http://127.0.0.1:5000`

Try each request in **Postman** (or a browser, for GET requests).
Save them in a Postman collection called **Store API**.

| # | Request | Status | Response body |
|---|---|---|---|
| 1 | `GET /health` | 200 OK | `{"status": "ok"}` |
| 2 | `GET /products` | 200 OK | A list of all products |
| 3 | `GET /products?category=Accessories` | 200 OK | Only products in the Accessories category |
| 4 | `GET /products/PR102` | 200 OK | One product (Mouse) |
| 5 | `GET /products/pr102` | 200 OK | The same product (codes are cleaned) |
| 6 | `GET /products/ZZ999` | 404 NOT FOUND | `{"error": "Product not found."}` |
| 7 | `GET /hello` | 404 NOT FOUND | Flask's own HTML "Not Found" page (no route for this address) |

## Example: `GET /products/PR102`

**Response status:** `200 OK`

**Response header:** `Content-Type: application/json`

**Response body:**

```json
{
  "category": "Accessories",
  "code": "PR102",
  "name": "Mouse",
  "price": 500,
  "stock": 50
}
```

## Example: `GET /products/ZZ999`

**Response status:** `404 NOT FOUND`

**Response body:**

```json
{
  "error": "Product not found."
}
```

## What to check in Postman

- The **status code** (top right): `200 OK` or `404 NOT FOUND`
- The **Body** tab: the JSON data
- The **Headers** tab: `Content-Type: application/json`
