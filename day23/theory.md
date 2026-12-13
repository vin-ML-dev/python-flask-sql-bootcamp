# Day 23: Start Your Flask Application

## Today's Topics

1. What are we building today?
2. How the web works: HTTP requests and responses
3. Request headers and status codes
4. What is Flask?
5. Routes and decorators: connect a web address to a Python function
6. Read values from the address and from query parameters
7. Return JSON data
8. The provided Flask starter
9. Check responses with Postman
10. Your first automated test with Flask's test client
11. Important terms

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

Our Python program works well, but only **one person**, sitting at **one computer**, can use it through the **menu**.

Today, we start turning it into a **web application**. Other programs (and later, web pages) can ask our app for data **over the web**.

Today, we will:
1. Create a **Flask** app using a **provided starter**.
2. Add **3 routes** (web addresses):
   - `/health`: check that the app is running
   - `/products`: list all products
   - `/products/PR102`: view one product
3. Check the responses with **Postman**.
4. Write our **first automated test** for the web app.

```
 Before (Day 15):   You ──► menu (input/print) ──► InventoryApp ──► JSON files

 Today (Day 23):    Browser / Postman ──► Flask routes ──► InventoryApp ──► JSON files
                                         (the SAME classes we already built)
```

> We **reuse** all our classes: `ProductManager`, `Storage`, and the rest. Flask is just a **new way to talk to them**.

> **Note:** our data is still saved in **JSON files**. When we learn **SQL**, the same routes will read from a **database** instead.

---

## 2. How the Web Works: HTTP Requests and Responses

**HTTP (Hypertext Transfer Protocol)** is the set of rules that programs use to **talk over the web**.

| Word | Meaning | Example |
|---|---|---|
| **Client** | The program that **asks** | A browser, Postman, a mobile app |
| **Server** | The program that **answers** | Our Flask app |
| **Request** | The **question** the client sends | "Give me product PR102" |
| **Response** | The **answer** the server sends back | The product's details |

```
   CLIENT (Postman)                          SERVER (our Flask app)
        │                                          │
        │ ── REQUEST:  GET /products/PR102 ──────► │
        │                                          │  finds the product
        │ ◄── RESPONSE: 200 OK + product JSON ──── │
        │                                          │
```

> **Think of a restaurant:** you (the **client**) give your order (the **request**) to the kitchen (the **server**), and the waiter brings your food (the **response**).

### Parts of a Web Address (URL)

```
http://127.0.0.1:5000/products?category=Accessories
└─┬─┘  └───┬───┘ └┬─┘└───┬───┘ └─────────┬─────────┘
protocol  host   port   path        query parameter
```

| Part | Meaning |
|---|---|
| `http://` | The **protocol** (the rules) |
| `127.0.0.1` | The **host**: `127.0.0.1` (also called `localhost`) means **this computer** |
| `5000` | The **port**: Flask uses port 5000 by default |
| `/products` | The **path**: which data we want |
| `?category=Accessories` | A **query parameter**: an extra option, like a filter |

### HTTP Methods

The **method** says **what the client wants to do**.

| Method | Meaning | Today? |
|---|---|---|
| **GET** | **Read** data | ✅ Yes |
| POST | Create new data | Day 24 |
| PATCH | Update data | Day 24 |

> When you type an address in your browser, the browser sends a **GET** request.

---

## 3. Request Headers and Status Codes

### Headers

**Headers** are **extra information** sent with a request or response, as `Name: value` pairs.

| Header | Sent in | Meaning |
|---|---|---|
| `Content-Type: application/json` | Response | "The body is **JSON** data" |
| `Content-Length: 95` | Response | The size of the body |
| `Accept: */*` | Request | "I can accept **any** type of answer" |
| `User-Agent: PostmanRuntime/7.x` | Request | Which program sent the request |

> You can see all headers in **Postman** (in the **Headers** tab).

### Status Codes

Every response has a **status code**: a **number** that says **what happened**.

| Code | Name | Meaning | Example |
|---|---|---|---|
| **200** | OK | ✅ Success | Product found |
| 201 | Created | ✅ New data created | Day 24 |
| 400 | Bad Request | ❌ The client sent wrong data | Day 24 |
| **404** | Not Found | ❌ The address or record **does not exist** | Product `ZZ999` |
| **500** | Internal Server Error | ❌ A **bug** in the server code | An unexpected error |

| Starts with | Meaning |
|---|---|
| **2**xx | Success ✅ |
| **4**xx | The **client** made a mistake ❌ |
| **5**xx | The **server** made a mistake ❌ |

---

## 4. What Is Flask?

**Flask** is a Python package for building **web applications**.
It receives HTTP requests, runs **our Python functions**, and sends back responses.

### Install Flask

We add `flask` to **`requirements.txt`**:

```
pytest
flask
```

```bash
pip install -r requirements.txt
```

### The Smallest Flask App

```python
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "Welcome to our store!"


if __name__ == "__main__":
    app.run(debug=True)
```

**Run it:**
```bash
python hello.py
```

```
 * Running on http://127.0.0.1:5000
```

Open **http://127.0.0.1:5000** in your browser → you see **Welcome to our store!** 🎉

| Code | Meaning |
|---|---|
| `Flask(__name__)` | Create a Flask **app** object |
| `@app.route("/")` | When someone visits `/`, run the function below |
| `app.run(debug=True)` | Start the web server. **Debug mode** shows helpful errors and restarts after code changes |

> Press **Ctrl + C** in the terminal to **stop** the server.

> ⚠️ Never name your own file `flask.py`. It would hide the real Flask package (like `csv.py` on Day 11).

---

## 5. Routes and Decorators

A **route** connects a **web address** to a **Python function**.

```python
@app.route("/health")
def health():
    return {"status": "ok"}
```

> Read it as: **"When a request comes for `/health`, run `health()` and send back what it returns."**

### What Is a Decorator?

A line starting with **`@`**, written **above a function**, is a **decorator**.
It **adds extra behaviour** to the function below it. We have already used some:

| Decorator | Day | What it does |
|---|---|---|
| `@staticmethod` | 13 | A method that does not need `self` |
| `@pytest.fixture` | 14 | Marks a function as a test fixture |
| `@app.route("/health")` | 23 | Connects a web address to the function |

### `@app.get`: A Shorter Way for GET Routes

```python
@app.get("/health")              # same as @app.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}
```

> We use **`@...get(...)`** for routes that **read** data.

---

## 6. Read Values from the Address and from Query Parameters

### Values in the Path: `<code>`

To view **one** product, the product code is **part of the address**:

```
/products/PR102
/products/PR105
```

We write the changing part in **angle brackets** `< >`. Flask passes it to the function:

```python
@app.get("/products/<code>")
def view_product(code):
    return {"you_asked_for": code}
```

| Request | `code` is |
|---|---|
| `GET /products/PR102` | `"PR102"` |
| `GET /products/pr105` | `"pr105"` |

### Query Parameters: `request.args`

**Query parameters** come **after `?`** in the address. They are **optional extras**, like filters.

```
/products?category=Accessories
```

```python
from flask import request


@app.get("/products")
def list_products():
    category = request.args.get("category")     # None if not given
    ...
```

| Request | `category` is |
|---|---|
| `GET /products` | `None` |
| `GET /products?category=Accessories` | `"Accessories"` |

> `request.args` works like a **dictionary**. Use **`.get()`** (Day 5), so a missing parameter gives `None` instead of an error.

| | Path value | Query parameter |
|---|---|---|
| **Looks like** | `/products/PR102` | `/products?category=Accessories` |
| **Read with** | A function parameter: `code` | `request.args.get("category")` |
| **Use for** | **Which** record | **Options** and **filters** |

---

## 7. Return JSON Data

Our app talks to **other programs**, so it answers in **JSON** (Day 10).

### `jsonify`

**`jsonify()`** turns Python data into a **JSON response**, and sets the header `Content-Type: application/json`.

```python
from flask import jsonify


@app.get("/health")
def health():
    return jsonify({"status": "ok"})
```

**Response:**
```json
{"status": "ok"}
```

### Return a Different Status Code

By default, the status code is **200**. To send another code, return **two values**: the data and the code.

```python
return jsonify({"error": "Product not found."}), 404
```

### Turn a `Product` Object into JSON

JSON cannot store **objects**. We already have `Product.to_dict()` from our classes, but it does **not** include the code (the code is the key in `products.json`). So we add it:

```python
def product_to_json(product) -> dict:
    """Return a Product as a dictionary, including its code."""
    data = product.to_dict()
    data["code"] = product.code
    return data
```

```json
{"category": "Accessories", "code": "PR102", "name": "Mouse", "price": 500, "stock": 50}
```

> Flask sorts JSON keys **alphabetically**, so `category` comes first. The data is the same.

---

## 8. The Provided Flask Starter

The **starter** (`web_app.py`) is **given to us**. It sets everything up **once**, when the app starts:

```python
def create_app(data_folder: Path = DATA_FOLDER) -> Flask:
    """PROVIDED STARTER: create the Flask app and connect our store objects."""

    app = Flask(__name__)

    # Create our InventoryApp (the same classes as the menu) and load the data.
    store = InventoryApp(data_folder)
    store.storage.load_data()

    # Keep the store inside the app, so every route can use it.
    app.config["STORE"] = store

    # Add our routes (from api_routes.py).
    app.register_blueprint(api)

    return app
```

| Part | Meaning |
|---|---|
| `create_app()` | A function that **builds** the app. This is called an **app factory**. |
| `InventoryApp(data_folder)` | Our **existing** classes, created once |
| `app.config["STORE"]` | A place to **keep** the store, so routes can find it |
| `data_folder` | Tests can pass a **temporary** folder, so real data is never touched (like Day 14) |
| `app.register_blueprint(api)` | **Connects** our routes to the app |

### Our Routes Live in a Blueprint

A **blueprint** is a **group of routes** kept in its **own file**. The starter connects it to the app.

**`api_routes.py`**
```python
from flask import Blueprint, current_app, jsonify, request

api = Blueprint("api", __name__)


def get_store():
    """Return the InventoryApp that the starter created."""
    return current_app.config["STORE"]


@api.get("/health")
def health():
    return jsonify({"status": "ok"})
```

| Code | Meaning |
|---|---|
| `Blueprint("api", __name__)` | Create a group of routes called `api` |
| `@api.get("/health")` | Same as `@app.get(...)`, but the route belongs to the blueprint |
| `current_app` | The app that is **running right now** |
| `get_store()` | A small helper: gets our `InventoryApp` from the running app |

> **Think of a blueprint like a plug-in board:** we build the routes on the board, and the starter **plugs it into** the app.

### Our Three Routes

```python
@api.get("/products")
def list_products():
    store = get_store()
    category = request.args.get("category")

    products = []
    for product in store.data.inventory.values():
        if category is None or product.category.lower() == category.lower():
            products.append(product_to_json(product))

    return jsonify(products)


@api.get("/products/<code>")
def view_product(code):
    store = get_store()

    try:
        product = store.products.get_product(code)     # reuse Day 15 method
    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    return jsonify(product_to_json(product))
```

> `get_product()` (Day 15) raises `ValueError` if the product does not exist. The route turns that into a **404** response.

### Run the Web App

```bash
python web_app.py
```

```
 * Serving Flask app 'web_app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment.
 * Running on http://127.0.0.1:5000
```

> The **WARNING** is normal. Flask's built-in server is for **learning and testing**. On **Day 30**, we run the app with a proper server (Waitress).

> The menu (`python main.py`) and the web app use the **same** classes and the **same** data files. Run **one at a time**.

---

## 9. Check Responses with Postman

**Postman** is a free app for **sending requests** and **seeing responses**, including the **status code** and **headers**.

### Send a Request

1. Start the web app: `python web_app.py`
2. Open **Postman** → click **New** → **HTTP**.
3. Choose **GET** and type the address: `http://127.0.0.1:5000/products/PR102`
4. Click **Send**.

**You see:**
- **Status:** `200 OK`
- **Body:** the product as JSON
- **Headers** tab: `Content-Type: application/json`

### Try These Requests

| Request | Status | Body |
|---|---|---|
| `GET /health` | 200 | `{"status": "ok"}` |
| `GET /products` | 200 | A list of all products |
| `GET /products?category=Accessories` | 200 | Only accessories |
| `GET /products/PR102` | 200 | The Mouse product |
| `GET /products/pr102` | 200 | The same (codes are cleaned, like on Day 3) |
| `GET /products/ZZ999` | **404** | `{"error": "Product not found."}` |
| `GET /hello` | **404** | Flask's own "Not Found" page (no route) |

> **Save** your requests in a Postman **collection** called `Store API`, so you can run them again later.

> GET requests also work in a **browser**. Postman shows **more**: status codes, headers, and (from Day 24) POST and PATCH.

---

## 10. Your First Automated Test with Flask's Test Client

Checking in Postman is done **by hand**. Like on Day 14, we also want an **automatic** test.

Flask has a **test client**: it sends requests to the app **without starting a server** or opening a browser.

### Fixture: An App with Temporary Data

```python
@pytest.fixture
def client(products_file):
    """A Flask test client. The app uses the temporary data folder."""
    app = create_app(data_folder=products_file.parent)
    return app.test_client()
```

> `products_file` is our Day 14 fixture: a temporary `products.json` with 2 products. The **real** `data` folder is never touched.

### Test the Routes

```python
def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_view_missing_product(client):
    response = client.get("/products/ZZ999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Product not found."}
```

| Code | Meaning |
|---|---|
| `client.get("/health")` | Send a **GET** request to `/health` |
| `response.status_code` | The status code, like `200` or `404` |
| `response.get_json()` | The response body, turned back into Python data |

```bash
pytest -v
```

---

## 11. Important Terms

| Term | Simple Meaning |
|---|---|
| **HTTP** | The rules programs use to talk over the web |
| **Client** | The program that sends a request (browser, Postman) |
| **Server** | The program that sends back a response (our Flask app) |
| **Request** | What the client asks for |
| **Response** | What the server sends back |
| **URL** | A web address, like `http://127.0.0.1:5000/products` |
| **`localhost` / `127.0.0.1`** | This computer |
| **Port** | A number that identifies a program on a computer (Flask uses 5000) |
| **Path** | The part of the URL after the port, like `/products` |
| **GET** | The HTTP method for reading data |
| **Header** | Extra information sent with a request or response |
| **Status code** | A number that says what happened: 200 OK, 404 Not Found |
| **Flask** | A Python package for building web applications |
| **Route** | Connects a web address to a Python function |
| **Decorator** | A line starting with `@` that adds behaviour to a function |
| **Path value** | A value inside the address: `/products/<code>` |
| **Query parameter** | An option after `?` in the address: `?category=Accessories` |
| **`request.args`** | The query parameters, read with `.get()` |
| **`jsonify()`** | Turns Python data into a JSON response |
| **API** | A way for programs to talk to our app, using requests and JSON |
| **App factory** | A function (`create_app`) that builds the app |
| **Blueprint** | A group of routes in its own file |
| **Debug mode** | Shows helpful errors and restarts the server after code changes |
| **Postman** | An app for sending requests and checking responses |
| **Test client** | Sends requests to the app in tests, without a server |

---

## Today's Hands-On

1. Install Flask: add `flask` to `requirements.txt` and run `pip install -r requirements.txt`.
2. Use the **provided starter** (`web_app.py`).
3. Add routes in `api_routes.py`:
   - `GET /health`: check the app is running
   - `GET /products`: list products, with an optional `?category=` filter
   - `GET /products/<code>`: view one product, or **404** if it does not exist
4. Check every route with **Postman**: status code, body, and the `Content-Type` header.
5. Write a **first automated test** with Flask's **test client**.

## Today's Git Task

Commit and push:
- ✅ The Flask setup (`web_app.py`, `requirements.txt`)
- ✅ The routes (`api_routes.py`)
- ✅ The request examples (`api_requests.md`)
- ✅ The test (`tests/test_api.py`)

```bash
git add .
git commit -m "Add Flask app with health and product routes"
git push
```

---

## Day 23 Summary

- **HTTP**: a **client** sends a **request**, the **server** sends a **response** with a **status code** and **headers**.
- **200** means success; **404** means not found; **4xx** is a client mistake; **5xx** is a server bug.
- **Flask** runs our Python functions when requests arrive. A **route** (`@api.get("/products")`) connects an address to a function.
- Read **path values** with `<code>` and **query parameters** with `request.args.get()`.
- Return **JSON** with `jsonify()`, and a different status code with `return jsonify(...), 404`.
- The **provided starter** creates the app and our **existing** `InventoryApp` once; routes **reuse** our classes.
- Check routes by hand with **Postman**, and automatically with Flask's **test client**.
