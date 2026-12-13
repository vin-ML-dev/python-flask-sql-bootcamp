# API Request Examples (Days 23-24)

Start the web app first:

```bash
python web_app.py
```

Base address: `http://127.0.0.1:5000`

Try each request in **Postman**. Save them in a Postman collection called **Store API**.

For **POST** and **PATCH** requests in Postman: open the **Body** tab → choose **raw** → choose **JSON** → type the JSON.

> POST and PATCH requests **change the data files**. Keep a copy of the `data` folder if you want to go back to the starting data.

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
