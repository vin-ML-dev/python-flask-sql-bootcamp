# Day 24: Add and Update Products through the API, and Build the Online Store

## Today's Topics

1. What are we building today?
2. REST: a common style for designing web APIs
3. Send JSON data in a request
4. Check incoming JSON: body, allowed fields, required fields, and data types
5. POST: create a product
6. PATCH: update a product
7. Return clear errors
8. Pagination: show a limited number of products at a time
9. The provided supplier routes, adapted for customers
10. Test POST and PATCH with the test client
11. Build the online store with HTML and CSS
12. Important terms

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

On Day 23, our API could only **read** products (GET).
Today, other programs can also **create** and **update** products, and **read** suppliers and customers.

Today, we will:
1. Add routes to **create** (POST) and **update** (PATCH) products.
2. **Check** every piece of incoming data, and return **clear errors**.
3. Show products **one page at a time** (pagination).
4. Adapt the **provided supplier routes** to make **customer routes**.
5. Try **invalid input**, **duplicate codes**, **missing products**, and **different pages**.
6. Build a simple **online store** with HTML and CSS that uses the **same data**.

---

## 2. REST: A Common Style for Designing Web APIs

**REST (Representational State Transfer)** is a **common style** for designing web APIs.
It is not a package; it is a set of **simple rules** that most APIs follow.

### Rule 1: The Address Names the **Thing** (a Resource)

A **resource** is a **thing** our API manages: products, suppliers, customers.
The address uses **nouns** (things), **not verbs** (actions):

| ✅ REST style | ❌ Not REST style |
|---|---|
| `/products` | `/getAllProducts` |
| `/products/PR102` | `/showProduct?code=PR102` |
| `POST /products` | `/createProduct` |

### Rule 2: The Method Says the **Action**

| Method | Action | Example | Success code |
|---|---|---|---|
| **GET** | **Read** | `GET /products/PR102` | 200 OK |
| **POST** | **Create** a new record | `POST /products` | **201 Created** |
| **PATCH** | **Update** part of a record | `PATCH /products/PR102` | 200 OK |

> The **same address** can do **different actions** with **different methods**:
> `GET /products/PR102` **reads** the product; `PATCH /products/PR102` **updates** it.

> **GET only reads.** A GET request must **never change** data.

### Our Product Routes

| Method and address | What it does |
|---|---|
| `GET /products` | List products, one page at a time |
| `GET /products/<code>` | View one product |
| `POST /products` | **Create** a product (**new today**) |
| `PATCH /products/<code>` | **Update** a product (**new today**) |

### Status Codes We Use Today

| Code | Name | When |
|---|---|---|
| **200** | OK | Read or updated successfully |
| **201** | Created | A **new** record was created |
| **400** | Bad Request | The client sent **invalid data** |
| **404** | Not Found | The record **does not exist** |
| **405** | Method Not Allowed | The address exists, but not with **this method** (for example `DELETE /products/PR102`) |
| **409** | Conflict | The record **already exists** (a **duplicate** code) |

---

## 3. Send JSON Data in a Request

A GET request only has an **address**. A **POST** or **PATCH** request also has a **body**: the data we send, in **JSON**.

```
POST /products
Content-Type: application/json

{"code": "PR110", "name": "Tablet", "price": 15000, "stock": 5, "category": "Electronics"}
```

> The header **`Content-Type: application/json`** tells the server: **"the body is JSON"**.

### Send a Body in Postman

1. Choose the method: **POST**
2. Address: `http://127.0.0.1:5000/products`
3. Open the **Body** tab → choose **raw** → choose **JSON**
4. Type the JSON → click **Send**

> Postman adds the `Content-Type: application/json` header for you.

### Read the Body in Flask

```python
from flask import request

data = request.get_json(silent=True)
```

| Body sent | `data` is |
|---|---|
| `{"code": "PR110", "price": 15000}` | A **dictionary**: `{"code": "PR110", "price": 15000}` |
| `hello` (not JSON) | `None` |
| (no body) | `None` |

> `silent=True` means: if the body is **not JSON**, give **`None`** instead of an error page. Then **we** return a clear error.

---

## 4. Check Incoming JSON

> ⚠️ **Never trust data from a client.** Anyone can send **anything**: missing fields, wrong types, extra fields, or no JSON at all.

We check **4 things**, in this order. Each check raises **`ValueError`** with a clear message (like Day 8). The route turns it into a **400** response.

| # | Check | Bad example | Error message |
|---|---|---|---|
| 1 | The body is a **JSON object** | `hello` | `Request body must be a JSON object.` |
| 2 | Only **allowed fields** | `{"colour": "black", ...}` | `Field not allowed: colour` |
| 3 | All **required fields** are there | no `price` | `Missing field: price` |
| 4 | Each field has the right **data type** | `"price": "abc"` | `price must be a number.` |

These checks live in a new file, **`api_checks.py`**, so **every** route can **reuse** them (DRY, Day 15).

### Check 1: The Body Is a JSON Object

```python
def get_json_body() -> dict:
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object.")

    return data
```

> **`isinstance(value, dict)`** is `True` if the value is a **dictionary**. We saw `isinstance()` on Day 14.

### Check 2: Allowed Fields

```python
def check_allowed_fields(data: dict, allowed: list) -> None:
    for field in data:
        if field not in allowed:
            raise ValueError(f"Field not allowed: {field}")
```

> **Why?** A typo like `"prise"` would be **silently ignored** without this check. Now the client is told about it.

### Check 3: Required Fields

```python
def check_required_fields(data: dict, required: list) -> None:
    for field in required:
        if field not in data:
            raise ValueError(f"Missing field: {field}")
```

### Check 4: Data Types

| JSON value | Python type | `isinstance` check |
|---|---|---|
| `"Tablet"` | `str` | `isinstance(value, str)` |
| `5` | `int` | `isinstance(value, int)` |
| `15000.5` | `float` | `isinstance(value, float)` |
| `true` / `false` | `bool` | `isinstance(value, bool)` |

```python
def check_number(data: dict, field: str) -> None:
    if field in data:
        value = data[field]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field} must be a number.")
```

> `isinstance(value, (int, float))` means: **is it an `int` OR a `float`?**

> ⚠️ **A surprise in Python:** `True` and `False` also count as `int` (`True` is `1`).
> So we **reject `bool` first**; otherwise `"stock": true` would be accepted as `1`.

| Function | Accepts | Used for |
|---|---|---|
| `check_text(data, field)` | Text | `code`, `name`, `category` |
| `check_number(data, field)` | Whole or decimal number | `price` |
| `check_whole_number(data, field)` | Whole number only | `stock` |

### Then Reuse Our Class Rules

The API checks are about the **shape** of the data. Our **classes** already check the **rules** of the store:

| Rule | Already checked by |
|---|---|
| Name cannot be empty | `ProductManager.add_product()` and `update_product()` |
| Price must be more than 0 | `ProductManager.add_product()` and `update_product()` |
| Stock cannot be negative | `ProductManager.add_product()` |

> We **don't** write these rules again. The route **calls** the method, and turns its `ValueError` into a **400**.

---

## 5. POST: Create a Product

All our routes are in **`web_app.py`**, like on Day 23. They use the same **`app`** and the same **`store`**.

```python
@app.post("/products")
def create_product():
    # STEP 1: Check the incoming JSON.
    try:
        data = get_json_body()
        check_allowed_fields(data, ["code", "name", "price", "stock", "category"])
        check_required_fields(data, ["code", "name", "price", "stock"])
        check_text(data, "code")
        check_text(data, "name")
        check_number(data, "price")
        check_whole_number(data, "stock")
        check_text(data, "category")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # STEP 2: The code must be new. 409 Conflict if it already exists.
    if store.products.find_product(data["code"]) is not None:
        return jsonify({"error": "Product code already exists."}), 409

    # STEP 3: Add it. add_product() checks the name, price > 0, and stock >= 0.
    try:
        store.products.add_product(
            data["code"],
            data["name"],
            data["price"],
            data["stock"],
            data.get("category", "General")
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # STEP 4: Save to the files, then send back the new product.
    store.storage.save_data()

    product = store.products.find_product(data["code"])
    return jsonify(product_to_json(product)), 201
```

> `@app.post(...)` works like `@app.get(...)` (Day 23), but only for **POST** requests.

| Step | What happens | Status if it fails |
|---|---|---|
| 1 | Check the JSON shape | 400 |
| 2 | Check for a duplicate code | **409** |
| 3 | `add_product()` checks the store rules | 400 |
| 4 | **Save** with `save_data()` (Day 10) and return the product | (**201** on success) |

> `category` is **optional**. `data.get("category", "General")` gives `"General"` if it is not sent.

> **Save after every change.** Otherwise, the new product is **lost** when the server stops.

---

## 6. PATCH: Update a Product

**PATCH** updates **only the fields that are sent**. Other fields **keep their values**.

```
PATCH /products/PR102
{"price": 550}
```

→ Only the **price** changes. The name, category, and stock stay the same.

```python
@app.patch("/products/<code>")
def update_product(code):
    # STEP 1: The product must exist.
    product = store.products.find_product(code)

    if product is None:
        return jsonify({"error": "Product not found."}), 404

    # STEP 2: Check the incoming JSON.
    try:
        data = get_json_body()
        check_allowed_fields(data, ["name", "price", "category"])
        if len(data) == 0:
            raise ValueError("No fields to update.")
        check_text(data, "name")
        check_number(data, "price")
        check_text(data, "category")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # STEP 3: Fields that are not sent keep their current values.
    # update_product() checks the name and the price.
    try:
        store.products.update_product(
            product.code,
            data.get("name", product.name),
            data.get("price", product.price),
            data.get("category", product.category)
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # STEP 4: Save to the files, then send back the updated product.
    store.storage.save_data()

    return jsonify(product_to_json(product))
```

> `data.get("name", product.name)` means: **use the new name if it was sent; otherwise keep the current name**.

### Why Is `stock` Not Allowed in PATCH?

Remember **Day 11**: **changing product details** and **changing stock** are **separate actions**.

> If PATCH allowed `{"stock": 999}`, anyone could **change the stock** without any goods arriving. ❌
> Stock changes only when stock is **received** or **sold**. On Day 25, we add a route for receiving stock.

| PATCH body | Result |
|---|---|
| `{"price": 550}` | ✅ 200: price updated |
| `{"name": "Wireless Mouse", "category": "Accessories"}` | ✅ 200: name and category updated |
| `{"stock": 999}` | ❌ 400: `Field not allowed: stock` |
| `{}` | ❌ 400: `No fields to update.` |

### POST vs PATCH

| | POST | PATCH |
|---|---|---|
| **Action** | Create a **new** record | Change an **existing** record |
| **Address** | `/products` | `/products/PR102` |
| **Required fields** | `code`, `name`, `price`, `stock` | None, but at least one field |
| **Success code** | **201** Created | **200** OK |
| **Record missing** | (not possible) | **404** |
| **Code already exists** | **409** | (not possible) |

---

## 7. Return Clear Errors

Every error uses the **same shape**, so clients always know where to find the message:

```json
{"error": "Missing field: price"}
```

Every route sends an error the **same way**: `jsonify` with an `"error"` key, then the **status code**:

```python
return jsonify({"error": "Product code already exists."}), 409
```

When a check raises a `ValueError`, we send **its message**:

```python
except ValueError as error:
    return jsonify({"error": str(error)}), 400
```

> `str(error)` turns the error into its **message**, like `"Missing field: price"`.

| ✅ Clear error | ❌ Unclear error |
|---|---|
| `{"error": "Missing field: price"}` | `{"error": "Bad request"}` |
| `{"error": "price must be a number."}` | `{"error": "Invalid"}` |
| Correct status code: **400**, **404**, **409** | Always 200, even when something failed |

> A good error message says **what** is wrong and **which field**, so the client can **fix** it.

---

## 8. Pagination: Show a Limited Number of Products at a Time

A real store may have **thousands** of products. Sending them **all** in one response is **slow**.

**Pagination** means: send products **one page at a time**.

```
GET /products?page=1&per_page=5     → products 1 to 5
GET /products?page=2&per_page=5     → products 6 to 10
```

| Query parameter | Meaning | Starting value |
|---|---|---|
| `page` | Which page | `1` |
| `per_page` | How many products on each page (1 to 50) | `5` |

> **Think of a book:** you don't read the whole book at once. You open **one page**.

### Which Products Go on a Page? Slicing (Day 4)

```python
start = (page - 1) * per_page
end = start + per_page

products[start:end]
```

| `page` | `per_page` | `start` | `end` | Products |
|---|---|---|---|---|
| 1 | 2 | 0 | 2 | 1st, 2nd |
| 2 | 2 | 2 | 4 | 3rd, 4th |
| 3 | 2 | 4 | 6 | 5th |
| 10 | 2 | 18 | 20 | none: `[]` |

> A page **after the last page** is **not an error**. It just has **no products**.

### The Response Includes Page Information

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

> `total` tells the client how many products there are **in all**, so it knows how many pages exist.

> ⚠️ On Day 23, `/products` returned a **list**. Now it returns an **object**, and the list is inside `"products"`.

### Check the Page Settings

Page settings come from the **address**, so they are **text** and must be **checked** too:

| Request | Status | Error |
|---|---|---|
| `?page=abc` | 400 | `page and per_page must be whole numbers.` |
| `?page=0` | 400 | `page must be 1 or more.` |
| `?per_page=100` | 400 | `per_page must be between 1 and 50.` |

---

## 9. The Provided Supplier Routes, Adapted for Customers

The store also needs **suppliers** (who sell to the store) and **customers** (who buy from the store).
Both have the **same details**, so **one class** is used for both:

**`contacts.py`**
```python
class Contact:
    """One supplier or one customer."""

    def __init__(self, code: str, name: str, phone: str, email: str = ""):
        self.code = code
        self.name = name
        self.phone = phone
        self.email = email
```

| Class | Job |
|---|---|
| `Contact` | One supplier or customer: code, name, phone, email |
| `ContactManager` | Find, get, and add contacts (like `ProductManager`) |

`InventoryApp` creates **two** managers: one for suppliers, one for customers.

```python
self.suppliers = ContactManager(self.data.suppliers, "Supplier")
self.customers = ContactManager(self.data.customers, "Customer")
```

They are saved in **`data/suppliers.json`** and **`data/customers.json`**.

### The Provided Supplier Routes

**`web_app.py`** comes with **supplier routes** (provided):

| Route | What it does |
|---|---|
| `GET /suppliers` | List suppliers |
| `GET /suppliers/<code>` | View one supplier (404 if missing) |
| `POST /suppliers` | Create a supplier (201; 409 duplicate; 400 invalid) |

### Adapt Them for Customers

**Adapting** means: **copy** the working supplier routes and **change** what is different.

| In the supplier route | Change to |
|---|---|
| `"/suppliers"` | `"/customers"` |
| `list_suppliers`, `view_supplier`, `create_supplier` | `list_customers`, `view_customer`, `create_customer` |
| `store.data.suppliers` | `store.data.customers` |
| `store.suppliers` | `store.customers` |
| `"Supplier not found."` | `"Customer not found."` |
| `"Supplier code already exists."` | `"Customer code already exists."` |

> The **checks** (`check_allowed_fields`, `check_required_fields`, `check_text`) and the helper **`contact_to_json`** stay the **same**. We **reuse** them.

**Example: the provided supplier route, and the adapted customer route**

```python
# PROVIDED
@app.get("/suppliers/<code>")
def view_supplier(code):
    supplier = store.suppliers.find_contact(code)

    if supplier is None:
        return jsonify({"error": "Supplier not found."}), 404

    return jsonify(contact_to_json(supplier))


# ADAPTED
@app.get("/customers/<code>")
def view_customer(code):
    customer = store.customers.find_contact(code)

    if customer is None:
        return jsonify({"error": "Customer not found."}), 404

    return jsonify(contact_to_json(customer))
```

---

## 10. Test POST and PATCH with the Test Client

The test client can send **POST** and **PATCH** requests with a **JSON body**:

```python
def test_create_product(client):
    response = client.post("/products", json={
        "code": "PR110", "name": "Tablet", "price": 15000, "stock": 5
    })

    assert response.status_code == 201


def test_update_stock_is_not_allowed(client):
    response = client.patch("/products/PR102", json={"stock": 999})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Field not allowed: stock"}

    # Stock is unchanged.
    assert client.get("/products/PR102").get_json()["stock"] == 50
```

| Code | Meaning |
|---|---|
| `client.post(address, json=...)` | Send a POST request with a JSON body |
| `client.patch(address, json=...)` | Send a PATCH request with a JSON body |

> The `client` fixture (from Day 23) is now in **`tests/conftest.py`**, so **every** test file can use it.
> It gives the app a `store` that uses a **temporary** data folder, so tests that create or update products **never change** the real data.

> **Test the rejected action too:** after a rejected PATCH, check that the data is **unchanged**.

---

## 11. Build the Online Store with HTML and CSS

The API sends **JSON**, which is good for **programs**. People want to see **pages**.
So our app now has **two parts**, and both use the **same `store`** and the **same data files**:

```
 Browser  ──►  store pages (HTML)  ──┐
                                     ├──►  store (our classes)  ──►  data/*.json
 Postman  ──►  JSON API  ────────────┘
```

> Add a product on the web page, and `GET /products` in Postman shows it too.

### The Pages

| Page | What it shows | Same idea in the API |
|---|---|---|
| `/` | Product cards | `GET /products` |
| `/?category=Accessories` | One category | `GET /products?category=Accessories` |
| `/?page=2` | The next products | `GET /products?page=2` |
| `/shop/PR102` | One product | `GET /products/PR102` |
| `/add-product` | A form to add a product | `POST /products` |
| `/edit-product/PR102` | A form to change a product | `PATCH /products/PR102` |
| `/contacts` | Suppliers and customers | `GET /suppliers`, `GET /customers` |
| `/add-supplier`, `/add-customer` | Forms to add a contact | `POST /suppliers`, `POST /customers` |

### The Files

```
code/
├── web_app.py          # the routes: PART 1 = pages, PART 2 = API
├── form_checks.py      # turn form text into numbers
├── templates/          # HTML pages
│   ├── base.html       # the shared layout
│   ├── shop.html
│   ├── product.html
│   └── ...
└── static/
    └── style.css       # colours, sizes, and layout
```

### One Layout for Every Page: `base.html`

The header, the menu, and the footer are the **same** on every page. We write them **once**, in `base.html`:

```html
<header> ... </header>

<main>
    {% block content %}{% endblock %}
</main>

<footer> ... </footer>
```

Every other page **uses** this layout and fills in the **block**:

```html
{% extends "base.html" %}

{% block content %}
<h1>Product not found</h1>
{% endblock %}
```

| Code | Meaning |
|---|---|
| `{% block content %}` in `base.html` | An **empty space** that each page can fill |
| `{% extends "base.html" %}` | "Use the layout from `base.html`" |
| `{% block content %}` in the page | What to put in the empty space |

> Change the menu in `base.html`, and it changes on **every page**. Don't Repeat Yourself (Day 15).

### Add the CSS

**CSS** files go in the **`static`** folder. `base.html` links to the file:

```html
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
```

In CSS, we choose an element and say how it looks:

```css
.price { font-size: 18px; font-weight: bold; }
```

> `.price` means: every element with `class="price"`, like `<p class="price">`.

> **Changed the CSS, but the page looks the same?** The browser kept the old file. Press **Ctrl + F5**.

### The Shop Page

The route picks the products. The template shows them.

```python
return render_template(
    "shop.html",
    products=products[start:end],
    categories=sorted(categories),
    category=category,
    page=page,
    has_next=end < len(products)
)
```

```html
{% for product in products %}
<a class="card" href="{{ url_for('product_page', code=product.code) }}">
    <h2>{{ product.name }}</h2>
    <p class="price">Rs {{ "%.2f" | format(product.price) }}</p>
</a>
{% endfor %}
```

| Code | Meaning |
|---|---|
| `products[start:end]` | One page of products (section 8) |
| `has_next` | `True` if there are more products, so the page shows a **Next** link |
| `"%.2f" \| format(product.price)` | Show the price with 2 decimal places: `500.00` |

> We send **`Product` objects** to the template. `product.name` reads the attribute (Day 13).

### The Add Product Form

```python
@app.route("/add-product", methods=["GET", "POST"])
def add_product_page():
    error = None

    if request.method == "POST":
        try:
            # The same add_product() as the menu and the API.
            store.products.add_product(
                request.form.get("code", ""),
                request.form.get("name", ""),
                read_price(request.form.get("price", "")),
                read_stock(request.form.get("stock", "")),
                request.form.get("category", "")
            )
            store.storage.save_data()

            # Go to the new product's page.
            return redirect(url_for("product_page", code=request.form["code"].strip().upper()))
        except ValueError as problem:
            error = str(problem)

    return render_template("add_product.html", form=request.form, error=error)
```

| Request | What happens |
|---|---|
| **GET** `/add-product` | Show the empty form |
| **POST** with good values | Save, then **redirect** to the new product's page |
| **POST** with a bad value | Show the form again, with the **error** and what the user typed |

### JSON Body or Form?

| | API: `POST /products` | Page: `/add-product` |
|---|---|---|
| **Who sends it** | A program (Postman) | A person, with a form |
| **Read with** | `request.get_json()` | `request.form.get("price")` |
| **Price arrives as** | A number: `15000` | **Text**: `"15000"` |
| **We must** | Check the type (`check_number`) | **Convert** it (`read_price`) |
| **On an error** | JSON and a 400 or 409 code | The form with a red message |
| **Then both call** | `store.products.add_product()` | `store.products.add_product()` |

> The store rules (empty name, price above 0, duplicate code) are written **once**, in our class.

### Why Does the Edit Page Use POST, Not PATCH?

An HTML form can send only **GET** and **POST**. So the edit **page** uses POST, and the edit **API** uses PATCH.
Both call `update_product()`, and **neither** can change the stock.

### Test a Form

```python
response = client.post("/add-product", data=NEW_PRODUCT)

assert response.status_code == 302                       # redirect
assert response.headers["Location"] == "/shop/PR110"
```

| Code | Sends |
|---|---|
| `client.post(address, json={...})` | A JSON body |
| `client.post(address, data={...})` | A **form** |

> **For now, anyone who opens the store can add and edit products.** That is fine on our own computer. We add form protection on Day 26 and a login on Day 27.

---

## 12. Important Terms

| Term | Simple Meaning |
|---|---|
| **REST** | A common style for web APIs: addresses name things, methods say the action |
| **Resource** | A thing the API manages, like products or customers |
| **POST** | The HTTP method to **create** a record |
| **PATCH** | The HTTP method to **update part** of a record |
| **Request body** | The data sent with a POST or PATCH request, in JSON |
| **`request.get_json(silent=True)`** | Reads the JSON body; gives `None` if it is not JSON |
| **Required field** | A field that must be sent |
| **Allowed fields** | The only fields a route accepts |
| **Data type check** | Checks a value is text, a number, or a whole number |
| **201 Created** | A new record was created |
| **400 Bad Request** | The client sent invalid data |
| **405 Method Not Allowed** | The address exists, but not with this method |
| **409 Conflict** | The record already exists (duplicate) |
| **Pagination** | Sending a limited number of records at a time, one page at a time |
| **`page` / `per_page`** | Which page, and how many records on each page |
| **Contact** | Our class for one supplier or one customer |
| **Adapt** | Copy working code and change what is different |
| **Template** | An HTML file that Flask fills with our data |
| **`base.html`** | The shared layout: header, menu, and footer |
| **`{% extends %}` / `{% block %}`** | Use a layout / fill a space in it |
| **CSS** | The language that sets colours, sizes, and layout |
| **`static` folder** | Where Flask looks for CSS files and images |
| **`request.form`** | The values typed in a form (always text) |
| **Redirect** | Send the browser to another page |

---

## Today's Hands-On

1. Add product routes in `web_app.py`:
   - **`POST /products`**: create a product (201)
   - **`PATCH /products/<code>`**: update name, price, or category (not stock)
2. Add the JSON checks in `api_checks.py` and **reuse** them.
3. Add **pagination** to `GET /products` (`?page=` and `?per_page=`).
4. Adapt the **provided supplier routes** to make **customer routes**.
5. In **Postman**, try (see `api_requests.md`):
   - **Invalid input**: a missing field, a wrong type, an extra field, a body that is not JSON
   - A **duplicate code** (409)
   - A **missing product** (404)
   - **Different pages**, an empty page, and an invalid page
6. Build the **online store**: open `http://127.0.0.1:5000`, then
   - Look at a **category** and the **next page**
   - **Add** a product. Try a wrong price first
   - **Edit** its price, then check it in Postman with `GET /products/<code>`
   - Add a **customer**
7. Add **tests** for the new routes and pages.

## Today's Git Task

Commit and push:
- ✅ The routes (`web_app.py`) and the contact classes (`contacts.py`)
- ✅ The input checks (`api_checks.py`)
- ✅ The request examples (`api_requests.md`)
- ✅ The online store (`templates/`, `static/`, `form_checks.py`)
- ✅ The tests (`tests/test_api_products.py`, `tests/test_api_contacts.py`, `tests/test_store_pages.py`)

```bash
git add .
git commit -m "Add product create/update routes, contacts, and the online store"
git push
```

---

## Day 24 Summary

- **REST**: the **address** names the thing (`/products`); the **method** says the action (**GET** read, **POST** create, **PATCH** update).
- **Never trust client data.** Check the **body**, **allowed fields**, **required fields**, and **data types**, then reuse our **class rules**.
- **POST** returns **201**; a duplicate returns **409**; invalid data returns **400**; a missing record returns **404**.
- **PATCH** changes **only the fields sent**. **Stock is not allowed**: stock changes only when stock is received or sold.
- Every error has the **same shape**: `return jsonify({"error": "..."}), 400`.
- **Pagination** sends one page at a time, using **slicing**: `products[start:end]`.
- **Adapt** working code (supplier routes) to build similar code (customer routes).
- The **online store** shows **HTML pages** from the same `store` and data as the API.
- **`base.html`** holds the shared layout, and **`static/style.css`** holds the styles.
- Form values are **text**: convert them, show errors in the form, and **redirect** after success.
