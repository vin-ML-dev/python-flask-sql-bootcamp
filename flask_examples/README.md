# Flask Examples for Beginners

Five small examples to learn Flask **before Day 23**.
Each example adds new ideas. Run them **in order**.

## Setup

```bash
pip install flask
```

Run an example (one at a time), then open the address in your browser:

```bash
python ex1_hello.py
```

```
 * Running on http://127.0.0.1:5000
```

Stop the server with **Ctrl + C** before running the next example.

> Never name your own file `flask.py`. It would hide the real Flask package.

## The Examples

| # | File | You learn |
|---|---|---|
| 1 | `ex1_hello.py` | Create an app, `@app.route`, return text and HTML, `debug=True` |
| 2 | `ex2_url_values.py` | Path values `<name>`, typed values `<int:number>`, query parameters `request.args.get()` |
| 3 | `ex3_json_api.py` | JSON with `jsonify`, `@app.get` / `@app.post`, reading a JSON body, status codes 200 / 201 / 400 / 404 / 409, a custom 404 handler |
| 4 | `ex4_templates.py` | HTML pages with `render_template`, Jinja `{{ }}`, `{% for %}`, `{% if %}`, `{# comments #}`, links with `url_for` |
| 5 | `ex5_forms.py` | HTML forms, GET and POST on one route, `request.form`, error messages, saving to a **JSON file**, `redirect` |

Examples 4 and 5 use the HTML files in the **`templates`** folder. Flask looks for templates in a folder with exactly this name.

## What to Try

### Example 1: `python ex1_hello.py`

| Open | You see |
|---|---|
| `/` | Welcome to our store! |
| `/about` | We sell laptops, mice, and keyboards. |
| `/contact` | A heading and a phone number (HTML) |
| `/nothing` | 404 Not Found (no route for this address) |

### Example 2: `python ex2_url_values.py`

| Open | You see |
|---|---|
| `/hello/Asha` | Hello, Asha! |
| `/square/5` | 5 x 5 = 25 |
| `/square/abc` | 404 Not Found (`<int:...>` accepts only whole numbers) |
| `/price?item=Mouse&qty=3` | 3 x Mouse = Rs 150 |
| `/price?item=Mouse` | 1 x Mouse = Rs 50 (`qty` uses the default) |
| `/price?qty=abc` | 1 x Pen = Rs 50 (`type=int` could not convert, so the default is used) |

### Example 3: `python ex3_json_api.py`

Use a browser for GET, and **Postman** for POST (Body → raw → JSON).

| Request | Body | Status | Response |
|---|---|---|---|
| `GET /products` | | 200 | All products |
| `GET /products/PR101` | | 200 | `{"name": "Laptop", "price": 55000}` |
| `GET /products/ZZ999` | | 404 | `{"error": "Product not found."}` |
| `POST /products` | `{"code": "PR103", "name": "Keyboard", "price": 1200}` | 201 | The new product |
| `POST /products` | Same again | 409 | `{"error": "Product code already exists."}` |
| `POST /products` | `{"code": "PR104", "name": "X"}` | 400 | `{"error": "Send code, name, and price."}` |
| `GET /hello` | | 404 | `{"error": "This address does not exist."}` (our custom 404) |

> The products are kept **in memory**. Stop and start the server, and the new product is gone.

### Example 4: `python ex4_templates.py`

| Open | You see |
|---|---|
| `/products` | A table of products. Mouse shows **Out of stock** in red. Names are links. |
| Click **Laptop** | `/products/PR101`: the Laptop details page, with a link back |
| `/products/ZZ999` | Product not found. (404) |

> Right-click → **View Page Source**: the `{# comments #}` are not there. Jinja removes them.

### Example 5: `python ex5_forms.py`

| Do this at `/add` | You see |
|---|---|
| Open the page the first time | No products yet. |
| Click **Add** with an empty name | Red error: Product name cannot be empty. |
| Name `Mouse`, price `abc` | Red error: Price must be a whole number, like 500. |
| Name `Mouse`, price `500` | Mouse is in the **Saved Products** table |
| Open **`products.json`** (next to `ex5_forms.py`) | `[{"name": "Mouse", "price": 500}]` |
| Stop the server, start it again, open `/add` | Mouse is **still there** (it was saved in the file) |
| Refresh the page after adding | Mouse is **not** added twice (thanks to the redirect) |
| Name `<b>Bold</b>`, price `10` | It shows as text, not bold. Jinja **escapes** HTML automatically, which keeps pages safe. |

> Delete `products.json` to start again with no products.

## Quick Reference

| Code | Meaning |
|---|---|
| `app = Flask(__name__)` | Create the app |
| `@app.route("/about")` | Connect an address to the function below |
| `@app.get(...)` / `@app.post(...)` | A route for GET only / POST only |
| `@app.route("/add", methods=["GET", "POST"])` | One route for both GET and POST |
| `<name>` / `<int:number>` | A value inside the address (text / whole number) |
| `request.args.get("qty", 1, type=int)` | A query parameter, with a default and a type |
| `request.get_json(silent=True)` | The JSON body (`None` if it is not JSON) |
| `request.form.get("name")` | A form field |
| `request.method` | `"GET"` or `"POST"` |
| `return jsonify(data), 201` | Send JSON with a status code |
| `render_template("page.html", x=5)` | Show an HTML template, sending it the value `x` |
| `{{ x }}`, `{% for %}`, `{% if %}`, `{# #}` | Jinja: show a value, loop, condition, comment |
| `url_for("product_list")` | Build the address of a route, from the function name |
| `redirect(url_for("add_product"))` | Send the browser to another page |
| `json.load(file)` / `json.dump(data, file)` | Read / save data in a JSON file (Day 10) |
| `@app.errorhandler(404)` | A custom response for "Not Found" |
| `app.run(debug=True)` | Start the server with helpful errors and auto-restart |
