# Inventory and Order Management System (Class-Based)

A program that helps a small store keep track of its products, stock, and customer orders. This version extends the Day 13 classes-and-objects lesson to the entire application.

## Project Files

| File | Main classes / purpose |
|---|---|
| `main.py` | `InventoryApp` — connects the objects and runs the 17-option menu |
| `data.py` | `StoreData` — shared inventory, order history and draft orders |
| `validation.py` | `Validator` — safe input and validation methods |
| `products.py` | `Product`, `ProductManager` — product attributes, stock and inventory operations (`get_product`, `format_line`) |
| `orders.py` | `Order`, `OrderManager` — confirmed orders, returns and cancellations |
| `reports.py` | `SalesReport` — sales statistics and report display |
| `storage.py` | `Storage` — load and save product, order and draft objects as JSON |
| `csv_files.py` | `CsvFiles` — import products and export low-stock reports |
| `money.py` | `Money` — exact Decimal money conversion |
| `draft_orders.py` | `DraftOrder`, `DraftOrderManager` — draft orders containing multiple OrderItem objects; **Day 25:** `find_draft_order`, `confirm_order`, `cancel_order` |
| `order_item.py` | `OrderItem` — one product line, with a saved unit price and line total |
| `summaries.py` | `OrderSummary` — build and save a readable order summary file |
| `web_app.py` | **Days 23-28:** the Flask web app: creates the app and the `InventoryApp`, and has all the routes: the online store pages and the JSON API |
| `templates/` | **Days 24-28:** the HTML pages of the online store (`base.html` is the shared layout, `form_fields.html` shows the boxes of a form) |
| `static/style.css` | **Days 24-28:** the styles of the online store |
| `form_checks.py` | **Days 24-25:** turn form text into a price, a stock number, or a quantity |
| `forms.py` | **Day 26:** the Flask-WTF form classes, with CSRF protection |
| `csrf_demo/other_site.html` | **Day 26:** class demo of a form from "another site" |
| `accounts.py` | **Day 27:** `AccountManager` — create accounts and check logins |
| `secret_key.py` | **Day 27:** reads the secret key from `.env` (makes one the first time) |
| `data/users.json` | **Day 27:** usernames and password hashes. Made by the app, never in Git |
| `.env.example` | **Day 27:** the names of the secret settings, without real values |
| `store_reports.py` | **Day 28:** `StoreReports` — sales, low-stock, and stock-history rows and totals |
| `stock_history.py` | **Day 28:** `StockChange` — one change of the stock |
| `data/stock_history.json` | **Day 28:** every stock change, with the date and the reason |
| `report_filters.py` | **Day 28:** reads and checks the report filters |
| `csv_download.py` | **Day 28:** makes a CSV download in memory |
| `report_checks.py` | **Day 28:** compares the reports with the saved files |
| `api_checks.py` | **Day 24:** checks for incoming JSON: body, allowed fields, required fields, data types, page settings |
| `contacts.py` | **Day 24:** `Contact`, `ContactManager` — suppliers and customers |
| `api_requests.md` | **Days 23-25:** request examples to try in Postman |
| `compare_order_item.py` | `OrderItemComparison` — compares the old calculation and the new method |
| `calculation_checks.py` | `CalculationChecks` — money, quantities, totals and saved-price checks |
| `file_practice.py` | `FilePractice` — tries good, missing and damaged JSON files |
| `data/` | Original JSON and CSV data and practice files |
| `data/suppliers.json`, `data/customers.json` | **Day 24:** sample suppliers and customers |
| `data/summaries/` | Saved order summary files (created when you save one) |
| `requirements.txt` | Project dependencies (pytest, flask, flask-wtf, python-dotenv) |
| `pytest.ini` | pytest settings: where to find the code and the tests |
| `tests/conftest.py` | Shared fixtures: `sample_product`, `app`, `products_file` |
| `tests/test_validation.py` | Tests for quantity and stock checks (`Validator`) |
| `tests/test_money.py` | Tests for price conversion (`Money.to_money`) |
| `tests/test_orders.py` | Tests for `OrderItem`, `DraftOrder` totals and saved prices |
| `tests/test_storage.py` | Tests for reading JSON files and saving/loading `Product` objects |
| `tests/test_summaries.py` | Tests for `get_product`, `OrderItem.format_line` and order summaries |
| `tests/test_api.py` | **Day 23:** tests for the GET routes, using Flask's test client |
| `tests/test_api_products.py` | **Day 24:** tests for creating and updating products, and pagination |
| `tests/test_api_contacts.py` | **Day 24:** tests for the supplier and customer routes |
| `tests/test_store_pages.py` | **Day 24:** tests for the online store pages |
| `tests/test_api_orders.py` | **Day 25:** order workflow tests for the API |
| `tests/test_order_pages.py` | **Day 25:** order workflow tests for the store pages |
| `tests/test_csrf.py` | **Day 26:** tests for the form errors and the CSRF protection |
| `tests/test_accounts.py` | **Day 27:** tests for the Create account page |
| `tests/test_login.py` | **Day 27:** tests for login, logout, and protected routes |
| `tests/test_reports.py` | **Day 28:** tests for the reports, filters, and downloads |
| `../theory.md` | Day 28 theory |

## Setup and run

From the `code` folder:

```bash
python -m venv .venv
```

Activate the environment using the command for your platform:

```bash
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
python main.py
```

## Run the web app (Days 23-28)

```bash
pip install -r requirements.txt
python web_app.py
```

**First run:** click **Log in**, and create the first account on the **Create account** page.
After that, only a logged-in operator can create more accounts (menu → **Accounts**).

Forgot the password? Stop the app, delete `data/users.json`, start the app, and create an account again. This deletes **all** accounts.

**Visitors** can only look at the shop and the products. Everything else needs a **login**.

Open http://127.0.0.1:5000 in a browser to see the **online store**. Stop the server with **Ctrl + C**.

### Online store pages (for people, in a browser)

| Page | What it does |
|---|---|
| `/signup` | Create an account (everyone for the first one, then only an operator) |
| `/login` | Log in as a store operator |
| `/accounts` | The usernames of the operators |
| `/` | Shop: product cards, category links, 3 products per page |
| `/shop/<code>` | One product, with an "Add to order" form |
| `/add-product` | Form to add a product |
| `/edit-product/<code>` | Form to change name, price, or category |
| `/contacts` | Suppliers and customers |
| `/add-supplier`, `/add-customer` | Forms to add a supplier or a customer |
| `/receive-stock` | Form to record goods that arrived |
| `/order-list` | All orders |
| `/order-list/<id>` | One order, with a **Confirm order** button |
| `/order-list/<id>/cancel` | Asks "Are you sure?" before cancelling an order |
| `/sales-report` | Sales, with date and product filters |
| `/low-stock` | Products with little stock |
| `/stock-history` | Every stock change, with date and product filters |
| `/sales-report/download`, `/low-stock/download`, `/stock-history/download` | The same report as a CSV file |

### JSON API (for programs, in Postman)

| Route | What it does |
|---|---|
| `GET /health` | Check the app is running |
| `GET /csrf-token` | Get the CSRF token for Postman |
| `GET /products` | List products, 5 per page (`?page=2&per_page=10`, `?category=Accessories`) |
| `GET /products/<code>` | View one product (404 if it does not exist) |
| `POST /products` | Create a product (201; 409 for a duplicate code; 400 for invalid input) |
| `PATCH /products/<code>` | Update name, price, or category (stock cannot be changed here) |
| `GET /suppliers`, `GET /suppliers/<code>`, `POST /suppliers` | Suppliers |
| `GET /customers`, `GET /customers/<code>`, `POST /customers` | Customers |
| `POST /stock-receipts` | Receive stock: `{"code": "PR101", "quantity": 5}` |
| `POST /orders`, `GET /orders`, `GET /orders/<id>` | Create, list, and view orders |
| `POST /orders/<id>/items` | Add an item: `{"code": "PR102", "quantity": 2}` (the price comes from the catalog) |
| `POST /orders/<id>/confirm` | Confirm: reduces stock (all or nothing; only once) |
| `POST /orders/<id>/cancel` | Cancel: gives stock back if confirmed (only once) |

`GET /health`, `GET /products`, and `GET /products/<code>` are public. The other routes need a login (401), and every POST and PATCH needs the header `X-CSRFToken` (400).

See `api_requests.md` for the login steps in Postman and the expected responses.

The web app and the menu (`python main.py`) use the **same** classes and the **same** data files.
Use one or the other at a time.

## Complete workflow

1. **Load products:** run `python main.py`. Products, orders, and draft orders load from the `data` folder.
2. **Prepare an order:** choose **14. Create Draft Order** and add several products. Press Enter to finish.
3. **Save its summary:** choose **16. Save Order Summary** and enter the draft order ID (for example `D1001`).
   The summary is saved in `data/summaries/`.

## Menu

| Option | Action |
|---|---|
| 1 | Display All Products |
| 2 | Search Product |
| 3 | Add New Product |
| 4 | Update Product Details |
| 5 | Place Customer Order |
| 6 | View Order History |
| 7 | Cancel Customer Order |
| 8 | Return Ordered Product |
| 9 | Delete Product |
| 10 | Generate Sales Report |
| 11 | Add Stock |
| 12 | Import Products (CSV) |
| 13 | Export Low-Stock Report (CSV) |
| 14 | Create Draft Order |
| 15 | View Draft Orders |
| 16 | Save Order Summary |
| 17 | Exit |

## Day 15 clean-up

| Change | Why |
|---|---|
| `ProductManager.get_product(code)` | One place for "find the product or raise `ValueError`", instead of repeating it in `update_product`, `delete_product`, `add_stock`, `place_order` and `add_item_to_draft` |
| `Validator.check_quantity` renamed to `Validator.check_stock` | Clearer: it checks the **stock**; `check_order_quantity` checks that the quantity is positive |
| `Product.format_line()` and `OrderItem.format_line()` | One place for how a product or an item is shown as text |
| `add_stock` reuses `Validator.check_order_quantity` | No repeated quantity check |
| `OrderSummary` keeps logic (`build_summary_text`, `save_order_summary`) separate from the menu (`save_summary_menu`) | Logic methods have no `input()` or `print()`, so they are easy to test and reuse |

## How the objects work together

```text
InventoryApp
  ├── StoreData (shared by all managers)
  │     ├── inventory: product code -> Product
  │     ├── order_history: list of Order
  │     ├── stock_history: list of StockChange
  │     └── draft_orders: list of DraftOrder
  │                            └── items: list of OrderItem
  ├── ProductManager
  ├── OrderManager
  ├── DraftOrderManager
  ├── SalesReport
  ├── StoreReports
  ├── Storage
  ├── CsvFiles
  └── OrderSummary (uses DraftOrderManager)
```

`InventoryApp.__init__()` creates one `StoreData` object and passes it to the managers. When an order reduces a product's stock, every manager sees the same `Product` object. A second application instance has its own independent data.

Domain objects use attributes and methods instead of dictionary indexing. The `to_dict()` and `from_dict()` methods translate between objects and the original JSON structure; dictionaries are also used for CSV rows and report results. The original data files do not need migration.

## Example: use objects without the menu

```python
from main import InventoryApp

app = InventoryApp()  # Empty in-memory data until load_data() is called.
app.products.add_product("PR102", "Mouse", 500, 50, "Accessories")
product = app.products.find_product("PR102")
print(product.name)  # Mouse

order = app.orders.place_order("PR102", 2, 10)
print(order.total)   # 900.0
print(product.stock) # 48

draft = app.drafts.create_draft_order()
item = app.drafts.add_item_to_draft(draft, "PR102", 2)
print(item.line_total())             # 1000.00
print(draft.calculate_order_total()) # 1000.00
```

This example does not save any practice data to disk. To use existing stored data, call `app.storage.load_data()`; to persist changes, call `app.storage.save_data()`.

The old module-level business functions have become methods on manager objects. For example, `find_product(code)` is now `app.products.find_product(code)`. The `to_money`, `check_order_quantity` and `check_stock` helper names remain available as aliases for the original theory examples, while application code uses the `Money` and `Validator` classes.

Confirmed orders retain the original numeric calculation, and draft order prices and totals retain exact `Decimal` calculations. Drafts do not reserve stock, just as in the original program.

## Run the practice checks

```bash
python compare_order_item.py
python calculation_checks.py
python file_practice.py
python storage.py
python report_checks.py
```

The first two scripts use practice objects without changing real data. `file_practice.py` intentionally demonstrates a missing and a damaged file. `storage.py` reads the saved files without changing them. `report_checks.py` (Day 28) compares the reports with the saved files.

## Run the tests

From the `code` folder:

```bash
pip install -r requirements.txt
pytest -v
```

All 139 tests should pass. The tests use temporary folders (`tmp_path`), so they never change the real `data` folder.

The `app` fixture in `tests/conftest.py` creates an `InventoryApp` whose data folder is a temporary folder, with two practice products. Tests use it like the program does: `app.products`, `app.drafts`, and so on.
