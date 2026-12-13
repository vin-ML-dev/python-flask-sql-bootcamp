# Inventory and Order Management System (Class-Based)

A program that helps a small store keep track of its products, stock, and customer orders. This version extends the Day 13 classes-and-objects lesson to the entire application.

## Project Files

| File | Main classes / purpose |
|---|---|
| `main.py` | `InventoryApp` — connects the objects and runs the original 16-option menu |
| `data.py` | `StoreData` — shared inventory, order history and draft orders |
| `validation.py` | `Validator` — safe input and validation methods |
| `products.py` | `Product`, `ProductManager` — product attributes, stock and inventory operations |
| `orders.py` | `Order`, `OrderManager` — confirmed orders, returns and cancellations |
| `reports.py` | `SalesReport` — sales statistics and report display |
| `storage.py` | `Storage` — load and save product, order and draft objects as JSON |
| `csv_files.py` | `CsvFiles` — import products and export low-stock reports |
| `money.py` | `Money` — exact Decimal money conversion |
| `draft_orders.py` | `DraftOrder`, `DraftOrderManager` — draft orders containing multiple OrderItem objects |
| `order_item.py` | `OrderItem` — one product line, with a saved unit price and line total |
| `compare_order_item.py` | `OrderItemComparison` — compares the old calculation and the new method |
| `calculation_checks.py` | `CalculationChecks` — money, quantities, totals and saved-price checks |
| `file_practice.py` | `FilePractice` — tries good, missing and damaged JSON files |
| `data/` | Original JSON and CSV data and practice files |
| `requirements.txt` | Project dependencies (pytest) |
| `pytest.ini` | pytest settings: where to find the code and the tests |
| `tests/conftest.py` | Shared fixtures: `sample_product`, `app`, `products_file` |
| `tests/test_validation.py` | Tests for quantity and stock checks (`Validator`) |
| `tests/test_money.py` | Tests for price conversion (`Money.to_money`) |
| `tests/test_orders.py` | Tests for `OrderItem`, `DraftOrder` totals and saved prices |
| `tests/test_storage.py` | Tests for reading JSON files and saving/loading `Product` objects |
| `../theory.md` | Day 14 theory |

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

## How the objects work together

```text
InventoryApp
  ├── StoreData (shared by all managers)
  │     ├── inventory: product code -> Product
  │     ├── order_history: list of Order
  │     └── draft_orders: list of DraftOrder
  │                            └── items: list of OrderItem
  ├── ProductManager
  ├── OrderManager
  ├── DraftOrderManager
  ├── SalesReport
  ├── Storage
  └── CsvFiles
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

The old module-level business functions have become methods on manager objects. For example, `find_product(code)` is now `app.products.find_product(code)`. The `to_money` and `check_order_quantity` helper names remain available as aliases for the original theory examples, while application code uses the `Money` and `Validator` classes.

Confirmed orders retain the original numeric calculation, and draft order prices and totals retain exact `Decimal` calculations. Drafts do not reserve stock, just as in the original program.

## Run the practice checks

```bash
python compare_order_item.py
python calculation_checks.py
python file_practice.py
python storage.py
```

The first two scripts use practice objects without changing real data. `file_practice.py` intentionally demonstrates a missing and a damaged file. `storage.py` reads the saved files without changing them.

## Run the tests

From the `code` folder:

```bash
pip install -r requirements.txt
pytest -v
```

All 19 tests should pass. The tests use temporary folders (`tmp_path`), so they never change the real `data` folder.

The `app` fixture in `tests/conftest.py` creates an `InventoryApp` whose data folder is a temporary folder, with two practice products. Tests use it like the program does: `app.products`, `app.drafts`, and so on.
