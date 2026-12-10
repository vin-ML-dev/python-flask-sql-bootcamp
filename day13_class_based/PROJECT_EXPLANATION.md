# Inventory and Order Management System — Complete Project Explanation

**Day 13 | Python classes and objects | Beginner-friendly guide**

This guide explains the class-based version of the project in `day13_oop.zip`. It describes every file, every class and method, the menu, how data moves through the application, and the rules used by the store. Keep this file in the `day13/code/` folder alongside `README.md` if you want to read it while studying the code.

> This is an explanation of the existing code, not a new implementation. The examples that create an `InventoryApp()` without loading or saving files use temporary in-memory data and do not change your saved inventory.

## Contents

1. [Project overview](#1-project-overview)
2. [Folder and file structure](#2-folder-and-file-structure)
3. [OOP concepts used in this project](#3-oop-concepts-used-in-this-project)
4. [How the classes work together](#4-how-the-classes-work-together)
5. [Every Python file explained](#5-every-python-file-explained)
6. [Data files explained](#6-data-files-explained)
7. [Other project files](#7-other-project-files)
8. [All 16 menu options](#8-all-16-menu-options)
9. [Complete application workflows](#9-complete-application-workflows)
10. [Business rules and calculations](#10-business-rules-and-calculations)
11. [How to set up and run](#11-how-to-set-up-and-run)
12. [Hands-on object-based example](#12-hands-on-object-based-example)
13. [Error handling and current limitations](#13-error-handling-and-current-limitations)
14. [Recommended learning order and practice](#14-recommended-learning-order-and-practice)

---

## 1. Project overview

Imagine you own a small electronics shop that sells laptops, mice, keyboards, monitors and USB cables. You need to know what products you have, how many units are available, what customers have purchased, and how much money the store has earned.

This project is a **command-line application (CLI)**. You interact with it by typing a menu number and entering information in the terminal. It does not use a graphical interface, website or database server.

The application can:

- Add, search, update, display and delete products.
- Increase stock when new goods arrive.
- Place single-product customer orders with discounts.
- Keep order history, cancel completed orders and process product returns.
- Calculate sales revenue and units sold after returns.
- Import product details from a CSV spreadsheet file.
- Export a CSV report of products with low stock.
- Create draft orders containing several different products.
- Save inventory, completed order history and drafts in JSON files so they can be loaded next time.

### Three important terms

| Term | Simple meaning |
|---|---|
| Inventory | All products currently registered in the shop, including their stock. |
| Stock | The number of units of a product available for sale. |
| Order | A record of a customer's purchase. A draft order is only a saved list of possible purchases, not a completed sale. |

### What changed in the OOP version?

Previously, the project used dictionaries and separate functions for much of its logic. The Day 13 theory introduces the `OrderItem` class. This version extends that idea to the whole application.

Instead of keeping every product as a dictionary, the inventory dictionary now contains `Product` objects. Order history contains `Order` objects. Draft orders contain `DraftOrder` objects, each of which contains `OrderItem` objects. Manager classes handle actions involving these objects.

Dictionaries are still useful: the project uses them to look up products by code, transfer data to and from JSON and CSV, and return sales report results. Object-oriented programming does not mean removing all dictionaries or lists.

---

## 2. Folder and file structure

The updated archive contains these files. This guide is an additional Markdown file, not part of the original archive.

```text
 day13/
 ├── theory.md
 └── code/
     ├── main.py
     ├── data.py
     ├── products.py
     ├── orders.py
     ├── draft_orders.py
     ├── order_item.py
     ├── validation.py
     ├── money.py
     ├── reports.py
     ├── storage.py
     ├── csv_files.py
     ├── compare_order_item.py
     ├── calculation_checks.py
     ├── file_practice.py
     ├── README.md
     ├── requirements.txt
     ├── .gitignore
     └── data/
         ├── products.json
         ├── orders.json
         ├── draft_orders.json
         ├── products_import.csv
         ├── low_stock_report.csv
         ├── bad_columns.csv
         └── broken_products.json
```

**Important:** `data.py` is a Python module that holds the application's data in memory. The `data/` folder contains files stored on disk. They have different roles.

### Quick file map

| File | Class(es) | Responsibility |
|---|---|---|
| `main.py` | `InventoryApp` | Creates the application objects and runs the menu. |
| `data.py` | `StoreData` | Holds shared collections in memory. |
| `products.py` | `Product`, `ProductManager` | Product data, searching, adding, editing, deleting and stock. |
| `orders.py` | `Order`, `OrderManager` | Completed customer purchases, discounts, cancellations and returns. |
| `draft_orders.py` | `DraftOrder`, `DraftOrderManager` | Drafts with several items and saved prices. |
| `order_item.py` | `OrderItem` | A single line in a draft order and its cost. |
| `validation.py` | `Validator` | Checks user input and order quantities. |
| `money.py` | `Money` | Converts values to two-decimal-place `Decimal` money. |
| `reports.py` | `SalesReport` | Calculates and displays sales statistics. |
| `storage.py` | `Storage` | Loads and saves JSON files. |
| `csv_files.py` | `CsvFiles` | Imports catalog details and exports low-stock products. |
| `compare_order_item.py` | `OrderItemComparison` | Demonstrates that the old and new calculations agree. |
| `calculation_checks.py` | `CalculationChecks` | Demonstrates money, quantity, draft total and saved-price checks. |
| `file_practice.py` | `FilePractice` | Demonstrates reading good, missing and damaged files. |

---

## 3. OOP concepts used in this project

### Class and object

A class is a blueprint. An object is one actual thing made from that blueprint. `Product` describes what a product looks like. A mouse and a keyboard can be two separate `Product` objects.

```python
from products import Product

mouse = Product("PR102", "Mouse", 500, 50, "Accessories")
keyboard = Product("PR103", "Keyboard", 1200, 30, "Accessories")

print(mouse.name)     # Mouse
print(keyboard.name)  # Keyboard
```

### Constructor (`__init__`), attributes and `self`

`__init__` runs automatically when Python creates an object. `self` means the particular object on which the method is running. Attributes are the values belonging to an object.

The `Product` constructor stores the code, name, price, stock and category as attributes. For example, `self.stock = stock` puts the supplied quantity inside the new product object.

### Instance methods

A method is a function defined inside a class. An instance method receives `self`, so it can read or change the object's data.

```python
mouse.add_stock(10)
print(mouse.stock)     # 60
print(keyboard.stock)  # 30 (unchanged)
```

Each object has its own attributes. Changing the mouse does not change the keyboard.

### Static methods (`@staticmethod`)

A static method does not need the data of a particular object. It does not receive `self` or `cls` automatically. For example, `Money.to_money()` can convert a value without creating a `Money` object, and `Validator.get_integer()` can read input without creating a `Validator` object.

```python
from money import Money

print(Money.to_money("12.345"))  # 12.35
```

### Class methods (`@classmethod`)

A class method receives the class itself as `cls`. The project uses class methods named `from_dict()` to create objects from saved records.

```python
from products import Product

saved = {"name": "Mouse", "price": 500, "stock": 50,
         "category": "Accessories"}
mouse = Product.from_dict("PR102", saved)
```

### Composition and shared objects

Composition means building a larger object using other objects. For example, a `DraftOrder` holds several `OrderItem` objects. `InventoryApp` creates manager objects and a shared `StoreData` object. It gives that same data object to each manager instead of creating separate inventory copies.

### Separation of responsibilities

Product data and simple product actions live in `Product`. Operations involving the full inventory and validation live in `ProductManager`. Similarly, `Order` holds one order, while `OrderManager` handles placing and returning orders. This separation makes it easier to find and change a particular feature.

### Encapsulation, abstraction, inheritance and polymorphism

The code groups data and related actions inside classes (basic encapsulation). It also hides many implementation details behind readable methods such as `app.orders.place_order(...)` (abstraction). However, attributes are public and can still be changed directly. There are no custom inheritance hierarchies, abstract base classes or deliberately implemented polymorphic interfaces. The project focuses mainly on the Day 13 topics: classes, objects, constructors, attributes, methods and reuse, with additional composition and serialization.

### Serialization and deserialization

JSON cannot directly store custom `Product` or `OrderItem` objects. `to_dict()` converts an object to a dictionary that can be saved; `from_dict()` reconstructs the object when the file is read. This is called serialization and deserialization.

### Type hints and special syntax

| Code | Meaning |
|---|---|
| `code: str` | The parameter is expected to be text. |
| `quantity: int` | The parameter is expected to be a whole number. |
| `-> bool` | The method is expected to return `True` or `False`. |
| `-> None` | The method does not return a useful result. |
| `Product \| None` | The result can be a product or `None`. |
| `**data` | Pass dictionary keys and values as named arguments. |
| `if __name__ == "__main__":` | Run the following code only if this file is executed directly. |

Type hints help readers and development tools. Python does not automatically enforce them at runtime.

---

## 4. How the classes work together

```text
InventoryApp (main.py)
│
├── data: StoreData
│   ├── inventory: dict[str, Product]
│   ├── order_history: list[Order]
│   └── draft_orders: list[DraftOrder]
│       └── items: list[OrderItem] (inside each DraftOrder)
│
├── products: ProductManager ──────┐
├── orders: OrderManager ──────────┤
├── drafts: DraftOrderManager ─────┤
├── reports: SalesReport ───────────┼── all use the same StoreData
├── storage: Storage ──────────────┤
└── csv_files: CsvFiles ────────────┘

OrderManager and DraftOrderManager also use ProductManager
for searching products. OrderItem uses Money and Validator.
```

Think of `InventoryApp` as the shop owner connecting all departments, `StoreData` as the shared working record, and each manager as a department responsible for a particular job.

For example, `ProductManager.find_product("PR102")` gives a reference to the actual product in `StoreData.inventory`. When `OrderManager` reduces that product's stock, `ProductManager` and `CsvFiles` immediately see its new stock. There is no need to copy the entire inventory between files.

### In memory vs. on disk

- **In memory (RAM):** Python objects used by the running program. They disappear when the program closes.
- **On disk:** JSON files and CSV files remain after closing the program.
- `Storage.load_data()` reads saved files and creates the objects.
- `Storage.save_data()` converts the objects back to JSON-compatible dictionaries and saves them.

```text
Saved JSON → read → from_dict() → objects in StoreData
                                       │
                                managers change data
                                       │
Saved JSON ← write ← to_dict()  ← updated objects
```

---

## 5. Every Python file explained

The methods below are written without `self` in their parameter lists for easier reading; Python automatically supplies `self` when an instance method is called.

### 5.1 `main.py` — the application entry point

**Class:** `InventoryApp`

This is the file you run to start the program. It does not contain the detailed product or order rules. Instead, it creates the objects, connects them, displays the main menu, and calls the correct manager method for the user's choice.

#### Attributes created by `__init__(data_folder=DATA_FOLDER)`

| Attribute | Object stored |
|---|---|
| `self.data` | A new `StoreData()` object. |
| `self.products` | A `ProductManager` sharing that data. |
| `self.orders` | An `OrderManager` sharing data and the product manager. |
| `self.drafts` | A `DraftOrderManager` sharing data and the product manager. |
| `self.reports` | A `SalesReport` sharing the data. |
| `self.storage` | A `Storage` object with the shared data and JSON file paths. |
| `self.csv_files` | A `CsvFiles` object with the shared data and CSV file paths. |

#### Methods

| Method | What it does |
|---|---|
| `__init__(data_folder=DATA_FOLDER)` | Builds the application with empty in-memory collections. The optional folder allows using a different data directory. It does not automatically load the files. |
| `run()` | Loads data, displays the menu repeatedly, calls the relevant methods, saves after options that may change data, and exits when option 16 is selected. |

#### What happens when the file is run?

```python
if __name__ == "__main__":
    InventoryApp().run()
```

1. Python creates the application and its connected objects.
2. `self.storage.load_data()` loads saved products and orders.
3. If loading raises `ValueError`, the program displays an error and stops rather than overwriting the damaged file.
4. A `while True` loop displays the menu until the user chooses Exit.
5. The `if`/`elif` conditions decide which manager method to call.
6. After choices `3, 4, 5, 7, 8, 9, 11, 12, 14`, it calls `self.storage.save_data()`. These are the menu choices that can change stored data. It does this even if a menu method reports a handled error or no change.
7. Unexpected exceptions during menu handling are caught and printed. Option 16 breaks out of the loop; it does not separately save on exit.

**Why this file exists:** There must be one place that brings all the different parts of the program together.

### 5.2 `data.py` — shared working memory

**Class:** `StoreData`

This small file is important because it provides a single place to hold the running application's collections. It does not read or write files by itself.

| Attribute | Initial value | What it holds |
|---|---|---|
| `inventory` | `{}` | Product code as key, `Product` object as value. |
| `order_history` | `[]` | `Order` objects, including completed, cancelled and fully returned orders. |
| `draft_orders` | `[]` | `DraftOrder` objects. |

The only method, `__init__()`, creates these empty collections for each new `StoreData` object.

```python
from data import StoreData
from products import Product

store = StoreData()
store.inventory["PR102"] = Product("PR102", "Mouse", 500, 50)
print(store.inventory["PR102"].stock)  # 50
```

The actual application normally adds products through `ProductManager` so validation is applied. The example above is only showing how the collection is structured.

A second `StoreData()` object has independent collections. The application no longer needs shared mutable module-level inventory or order lists.

### 5.3 `products.py` — products and inventory management

This module contains two classes because one product and the management of many products are different responsibilities.

#### Class 1: `Product`

Represents one item sold by the store, such as a mouse.

| Attribute | Example | Meaning |
|---|---|---|
| `code` | `PR102` | Unique product identifier in the inventory. |
| `name` | `Mouse` | Product name. |
| `price` | `500` | Price of one unit in rupees. |
| `stock` | `50` | Available units. |
| `category` | `Accessories` | Group to which the product belongs; constructor default is `General`. |

| Method | What it does / returns |
|---|---|
| `__init__(code, name, price, stock, category="General")` | Stores the supplied values. |
| `update_details(name, price, category)` | Changes name, price and category; leaves code and stock unchanged. |
| `add_stock(quantity)` | Adds units to stock and returns the updated stock. |
| `remove_stock(quantity)` | Subtracts units from stock. |
| `to_dict()` | Returns name, price, stock and category for JSON. Code is excluded because it is the key in `products.json`. |
| `from_dict(code, data)` | Class method that creates a product from its saved code and dictionary. |

The simple `Product` methods assume valid values. It is the managers' responsibility to check business rules before calling them.

#### Class 2: `ProductManager`

This class uses the shared inventory to search and manage all products. Its `__init__(data)` stores the shared `StoreData` reference as `self.data`.

| Method | What it does / returns |
|---|---|
| `find_product(product_code)` | Removes surrounding spaces, converts the code to uppercase, returns the matching `Product` or `None`. |
| `display_products()` | Prints every product with number, code, name, price, stock and category; prints a message if inventory is empty. |
| `search_product_menu()` | Reads a code, uses `find_product()` and prints the product or a not-found message. |
| `add_product(code, name, price, stock, category="General")` | Validates inputs, creates a new `Product`, stores it under the normalized code, and returns `True`. |
| `add_product_menu()` | Collects product details with input helpers, calls `add_product()` and prints the result. |
| `update_product(code, name, price, category)` | Finds an existing product, validates its new name and price, calls `update_details()`, returns `True`. Stock is preserved. |
| `update_product_menu()` | Collects new details, calls `update_product()` and prints success or an error. |
| `delete_product(code)` | Normalizes code, checks that the product exists and has no orders with status `Completed`, deletes it, returns `True`. |
| `delete_product_menu()` | Reads the code and asks for `yes` confirmation before calling `delete_product()`. |
| `add_stock(code, quantity)` | Finds the product, checks that quantity is positive, calls `product.add_stock()` and returns the new stock. |
| `add_stock_menu()` | Reads product code and positive received quantity, calls `add_stock()`, prints new stock. |

#### Example: adding a product

```python
from main import InventoryApp

app = InventoryApp()
app.products.add_product(" pr102 ", "Mouse", 500, 50, "Accessories")
product = app.products.find_product("pr102")
print(product.code)   # PR102
print(product.stock)  # 50
print(app.products.add_stock("PR102", 10))  # 60
```

The add method rejects an empty code or name, a duplicate code, a price of zero or less, and negative stock. A blank category becomes `General` when adding a product; updating a product simply strips the category text and can leave it blank.

Deletion is blocked while any completed order exists for the product, because a cancellation or return may need to restore that product's stock. Draft orders do not block deletion.

**Imports used:** `StoreData` for the shared collections; `Validator` for safe numeric input.

If you run `python products.py` directly, it displays an empty inventory using a fresh `StoreData` object; it does not load the saved products.

### 5.4 `orders.py` — confirmed customer orders

A confirmed order is an actual sale that reduces available stock. In this project, one confirmed `Order` represents one product type, possibly with multiple units.

#### Class 1: `Order`

Holds a snapshot of the purchased product and the order's details. Later changes to the product's name or price do not automatically change the stored order.

| Attribute | Example | Meaning |
|---|---|---|
| `order_id` | `1001` | Integer order identifier. |
| `order_date` | `2026-12-10` | Date of the sale as text. |
| `product_code` | `PR102` | Code of the purchased product. |
| `product_name` | `Mouse` | Name at the time of purchase. |
| `quantity` | `2` | Original units ordered. |
| `returned_quantity` | `0` | Units returned so far. |
| `unit_price` | `500` | Price per unit at purchase time. |
| `discount` | `10` | Discount percentage. |
| `total` | `900.0` | Original final amount after discount. |
| `status` | `Completed` | Current order state. |

| Method | What it does / returns |
|---|---|
| `__init__(order_id, order_date, product_code, product_name, quantity, returned_quantity, unit_price, discount, total, status)` | Saves all order details as attributes. |
| `remaining_quantity()` | Returns `quantity - returned_quantity`. This is the number of units not recorded as returned; managers also check status before acting. |
| `remaining_revenue()` | Returns the proportional revenue for units not returned: `total * remaining_quantity() / quantity`. SalesReport calls it only for completed orders. |
| `cancel()` | Sets status to `Cancelled`. Stock restoration is handled separately by the manager. |
| `record_return(quantity)` | Adds to returned quantity, sets status to `Returned` if all units have been returned, and returns remaining quantity. |
| `to_dict()` | Returns all ten saved attributes in a JSON-compatible dictionary. |
| `from_dict(data)` | Class method that recreates an order using `cls(**data)`. |

#### Class 2: `OrderManager`

Coordinates orders and inventory. Its `__init__(data, products)` stores the shared data and a `ProductManager` reference as `self.data` and `self.products`.

| Method | What it does / returns |
|---|---|
| `calculate_total(price, quantity, discount=0)` | Calculates price × quantity minus the percentage discount. Returns the final numeric total. |
| `place_order(code, quantity, discount=0)` | Finds product, validates stock and discount, calculates total, creates an `Order`, reduces stock, adds order to history and returns the order. |
| `order_menu()` | Collects code, positive quantity and valid discount, calls `place_order()`, prints a receipt or error. |
| `order_history_menu()` | Prints all orders, including original total, returned units and current status. |
| `cancel_order(order_id)` | Finds a completed order and its product, restores only the units not yet returned, changes status to `Cancelled`, returns `True`. |
| `cancel_order_menu()` | Reads order ID, calls `cancel_order()`, displays success or error. |
| `return_product(order_id, quantity)` | Checks positive quantity, order status, remaining returnable units and product existence; restores stock, records returned units and returns the number still returnable. |
| `return_product_menu()` | Reads order ID and return quantity, calls `return_product()` and prints the result. |

#### How a new order is placed

For a mouse costing Rs 500, with 50 units available, a purchase of 2 units at a 10% discount works like this:

```text
Subtotal       = 500 × 2 = 1000
Discount       = 1000 × 10 / 100 = 100
Final total    = 1000 - 100 = 900
Stock          = 50 - 2 = 48
Order status   = Completed
```

`place_order()` normalizes the product code and checks that the product exists. It calls `Validator.check_quantity()` and checks the discount before it changes any stock. The first confirmed order ID is `1001`; each next ID is `1001 + len(order_history)`. History records are retained, including cancelled and returned orders, so this sequence continues when saved history is reloaded.

#### Order statuses

```text
                       cancel remaining units
Completed ─────────────────────────────────────→ Cancelled
    │
    │ return some units (still Completed)
    ├──────────────────┐
    │                  │
    └←─────────────────┘
    │ return all ordered units
    └───────────────────────────────────────────→ Returned
```

- `Completed`: sale exists and has not been fully returned or cancelled.
- `Cancelled`: order was cancelled; remaining unreturned units were restored to inventory.
- `Returned`: all originally ordered units have been returned.

Neither a cancelled nor a fully returned order can be cancelled again or processed for further returns through the manager.

**Imports used:** `datetime.date` to get today's date, `StoreData`, `ProductManager` and `Validator`.

### 5.5 `draft_orders.py` — multi-product draft orders

A draft is a possible future purchase, like a shopping cart. A draft can contain multiple products, but creating it does not reduce or reserve stock, and it is not counted as a sale. This project has no option to confirm a draft into a real order.

#### Class 1: `DraftOrder`

| Attribute | Example | Meaning |
|---|---|---|
| `order_id` | `D1001` | Text identifier starting with `D`. |
| `created_at` | `2026-12-10 10:30:00` | Creation date and time as text. |
| `status` | `Draft` | Default status for a draft. |
| `items` | `[OrderItem(...), ...]` | List of individual product lines. |

| Method | What it does / returns |
|---|---|
| `__init__(order_id, created_at=None, status="Draft")` | Stores ID and status, uses the current time if no date/time is supplied, creates an empty items list. |
| `add_item(item)` | Appends an existing `OrderItem` to the list. |
| `calculate_order_total()` | Starts with `Decimal("0.00")` (through Money) and adds each item's line total. Returns a `Decimal`. |
| `to_dict()` | Converts the draft and all its items to dictionaries; stores the calculated total as text. |
| `from_dict(data)` | Class method that recreates the draft and its item objects using their saved values. |

#### Class 2: `DraftOrderManager`

`__init__(data, products)` stores shared data and the product manager reference.

| Method | What it does / returns |
|---|---|
| `create_draft_order()` | Creates a draft with ID `D` + (`1001 + len(draft_orders)`), appends it to the shared list and returns the `DraftOrder`. |
| `add_item_to_draft(order, code, quantity)` | Looks up the product, creates an `OrderItem` using its current name and price, adds the item to the specified draft and returns it. Raises `KeyError` if product is missing. |
| `calculate_order_total(order)` | Delegates the calculation to `order.calculate_order_total()` and returns the total. |
| `draft_order_menu()` | Creates a draft and repeatedly asks for product codes and quantities. Blank code finishes entry. Invalid entries show errors. Empty drafts are removed. Prints the final total. |
| `view_draft_orders_menu()` | Displays each draft's ID, date/time, status, item quantities, saved unit prices, line totals and grand total. |

#### Example

```python
from main import InventoryApp

app = InventoryApp()
app.products.add_product("PR102", "Mouse", 500, 50)
app.products.add_product("PR105", "USB Cable", 200, 20)

draft = app.drafts.create_draft_order()
app.drafts.add_item_to_draft(draft, "PR102", 2)
app.drafts.add_item_to_draft(draft, "PR105", 3)
print(draft.calculate_order_total())  # 1600.00
```

| Product | Quantity | Unit price | Line total |
|---|---:|---:|---:|
| Mouse | 2 | 500.00 | 1000.00 |
| USB Cable | 3 | 200.00 | 600.00 |
| **Draft total** | | | **1600.00** |

If the mouse price later changes to Rs 550, the existing draft still uses Rs 500 per mouse. A newly added line uses the price at the time that line is created. The manager does not combine duplicate product lines automatically. A draft quantity can exceed current stock because only positivity is checked, not availability.

**Imports used:** `datetime` for creation time; `Decimal` and `Money` for accurate totals; `OrderItem` for each line; `StoreData`, `ProductManager` and `Validator`.

### 5.6 `order_item.py` — one product line in a draft

**Class:** `OrderItem`

This is the main class introduced in the original Day 13 theory. It keeps a product line's data and its line-total calculation together.

| Attribute | Example | Meaning |
|---|---|---|
| `code` | `PR102` | Product code, stripped and converted to uppercase. |
| `name` | `Mouse` | Saved name for this line. |
| `unit_price` | `Decimal("500.00")` | Saved price, converted using Money. |
| `quantity` | `2` | Units on this line. |

| Method | What it does / returns |
|---|---|
| `__init__(code, name, unit_price, quantity)` | Calls `Validator.check_order_quantity()`, normalizes the code and converts price to Decimal before storing the attributes. |
| `line_total()` | Returns `self.unit_price * self.quantity` as a Decimal. |
| `to_dict()` | Returns code, name, quantity, unit price as text, and calculated line total as text. |
| `from_dict(data)` | Class method that creates an item using its saved code, name, unit price and quantity, not the current inventory price. |

```python
from order_item import OrderItem

item = OrderItem("PR102", "Mouse", 500, 2)
print(item.line_total())  # 1000.00
print(item.to_dict())
```

Output dictionary:

```python
{'code': 'PR102', 'name': 'Mouse', 'unit_price': '500.00',
 'quantity': 2, 'line_total': '1000.00'}
```

`OrderItem("PR102", "Mouse", 500, 0)` raises a `ValueError`. The menu rejects fractional input before creating an item. The validation helper itself only checks that the quantity is greater than zero; it does not independently check the type when called directly.

**Difference from Product:** A `Product` is a catalog record with stock and a current price. An `OrderItem` is a snapshot of a quantity and price in a draft. Changing a `Product` later does not change an existing `OrderItem`.

**Difference from Order:** `Order` represents the actual sale, with status, returns, discount and order date. `OrderItem` only represents one line in a draft.

### 5.7 `validation.py` — safe input and validation

**Class:** `Validator`

This class contains reusable static methods. It does not store inventory, orders or other instance attributes, and it does not have a custom constructor. The methods help prevent bad input from reaching the business logic.

| Static method | What it does / returns |
|---|---|
| `get_integer(message)` | Displays the prompt and uses `int()` to read a whole number. If conversion fails, prints an error and asks again. Zero and negative integers are accepted by this method. |
| `get_positive_integer(message)` | Reuses `get_integer()`, then rejects values less than or equal to zero. Repeats until valid. |
| `get_positive_float(message)` | Reads a number using `float()`. Rejects numbers less than or equal to zero and invalid numeric text; repeats on error. Used for product prices. |
| `get_discount(message)` | Reads a floating-point value and checks that it lies from 0 to 100, inclusive. Repeats on error. |
| `check_quantity(product, quantity)` | Raises `ValueError` when quantity is zero/negative or greater than the product's available stock. Otherwise returns normally. Used for confirmed orders. |
| `check_order_quantity(quantity)` | Raises `ValueError` if quantity is zero or negative. Used by `OrderItem` for draft lines. The menu handles integer conversion separately. |

For example:

```python
from validation import Validator

quantity = Validator.get_positive_integer("Enter quantity: ")
```

Typing `abc` or `2.5` fails integer conversion. Typing `0` or `-3` fails the positive-number check. Typing `3` returns the integer `3`.

The module imports `TYPE_CHECKING` from `typing` and imports `Product` only for type-checking tools. The string annotation `"Product"` avoids a circular runtime import: `products.py` already imports `Validator`.

At the bottom of the file, names such as `get_integer`, `check_quantity` and `check_order_quantity` are aliases for the corresponding `Validator` methods. These keep examples from the earlier theory working. They are not separate copies of the validation logic.

### 5.8 `money.py` — exact money calculations

**Class:** `Money`

Ordinary Python floating-point numbers can produce small rounding surprises. For example, `0.1 + 0.2` can display `0.30000000000000004`. The `Decimal` type is useful when we want exact decimal amounts for these money calculations.

The class is stateless and has one static method:

| Method | What it does / returns |
|---|---|
| `to_money(value)` | Converts the value to text, then to `Decimal`, and rounds it to two decimal places using `ROUND_HALF_UP`. Returns a `Decimal` object. |

The important expression is:

```python
Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
```

- `str(value)` converts the input into text before Decimal conversion.
- `Decimal(...)` creates a decimal number.
- `quantize(Decimal("0.01"))` sets the result to two decimal places.
- `ROUND_HALF_UP` rounds halfway values away from zero; for positive prices, the last digit rounds upward at a halfway value.

```python
from money import Money

print(Money.to_money(500))       # 500.00
print(Money.to_money("499.99"))  # 499.99
print(Money.to_money("12.345"))  # 12.35
```

`to_money = Money.to_money` at the bottom is a compatibility alias for the earlier theory examples. The current draft implementation uses `Money.to_money(...)`.

**Important:** not every amount in this project is a Decimal. Product prices and confirmed orders preserve the original numeric approach (`int`/`float`); draft prices and totals use Decimal. The money helper converts amounts but does not check whether a price is positive.

### 5.9 `reports.py` — sales report

**Class:** `SalesReport`

This class reads confirmed order history to calculate sales statistics. It does not modify inventory or orders, and it does not include drafts in sales.

| Method | What it does / returns |
|---|---|
| `__init__(data)` | Stores the shared `StoreData` object as `self.data`. |
| `generate_sales_report()` | Loops through order history, counts the statuses, and calculates net units sold and revenue. Returns a dictionary with six report values. |
| `sales_report_menu()` | Calls `generate_sales_report()` and prints all six statistics; rounds displayed revenue to two decimal places. |

| Report dictionary key | Meaning |
|---|---|
| `total_orders` | Number of records in confirmed order history, including cancelled and returned orders. |
| `completed_orders` | Number with status `Completed`, including partially returned orders. |
| `cancelled_orders` | Number with status `Cancelled`. |
| `returned_orders` | Number with status `Returned` (fully returned). |
| `total_items_sold` | Sum of remaining quantities from completed orders. |
| `total_revenue` | Sum of remaining revenue from completed orders, after accounting for returns and the original discounts. |

Example: an order of 4 units has a total of Rs 1,800 after discount. If one unit is returned, its status remains `Completed` and the report counts 3 units and Rs 1,350 in revenue:

```text
1800 × (4 - 1) / 4 = 1350
```

If the remaining order is cancelled later, the record contributes zero units and zero revenue to the report, but still appears in order history. The original `Order.total` remains unchanged.

### 5.10 `storage.py` — reading and writing JSON files

**Class:** `Storage`

This module is responsible for persistence: keeping information after the program closes. It uses the built-in `json` module and `pathlib.Path` for file paths.

#### Module-level path constants

| Constant | Meaning |
|---|---|
| `PROJECT_FOLDER` | The folder containing `storage.py` (the `code/` folder). |
| `DATA_FOLDER` | `PROJECT_FOLDER / "data"`. |
| `PRODUCTS_FILE` | Default path to `products.json`. |
| `ORDERS_FILE` | Default path to `orders.json`. |
| `DRAFTS_FILE` | Default path to `draft_orders.json`. |

These are path constants, not mutable global inventory data. The `Storage` object builds its own paths from the folder supplied to its constructor.

#### Attributes and methods

`__init__(data, data_folder=DATA_FOLDER)` stores `self.data`, `self.data_folder`, `self.products_file`, `self.orders_file` and `self.drafts_file`.

| Method | What it does / returns |
|---|---|
| `read_json_file(path, empty_value)` | Static method. If the file is missing, prints a message and returns the supplied empty value. If it exists, reads JSON. Invalid JSON raises `ValueError`. |
| `write_json_file(path, data)` | Static method. Creates the immediate parent folder if needed, writes formatted JSON to a temporary `.tmp` file, and replaces the real file after writing finishes. |
| `load_data()` | Reads the three JSON files, converts records into Product, Order and DraftOrder objects, and then replaces the contents of the shared collections. Converts common record-construction errors to `ValueError`. |
| `save_data()` | Converts objects to dictionaries using `to_dict()` and writes products, orders and drafts to their corresponding JSON files. |

#### How loading works

1. Read `products.json` (default `{}` if missing), `orders.json` (default `[]`) and `draft_orders.json` (default `[]`).
2. Convert product records using `Product.from_dict(code, row)`.
3. Convert confirmed orders using `Order.from_dict(row)`.
4. Convert drafts using `DraftOrder.from_dict(row)`, which also calls `OrderItem.from_dict()` for each item.
5. Only after all these conversions succeed, clear and refill the shared collections. This keeps the same collection objects while updating their contents.

#### How saving works

For each JSON file, `write_json_file()` first writes a temporary file such as `products.tmp`. When the writing completes, `temp_path.replace(path)` replaces `products.json` with the new file. Writing the temporary file first reduces the risk of losing the existing file if writing fails. It does not make the three separate JSON writes a single transaction.

`json.dump(data, file, indent=4)` creates readable, indented JSON. Draft money values are strings because JSON cannot directly encode Python `Decimal` objects.

Running `python storage.py` directly loads existing data and prints the number of products, confirmed orders and draft orders. It does not save anything.

### 5.11 `csv_files.py` — product import and low-stock export

**Class:** `CsvFiles`

CSV stands for comma-separated values. A CSV file is a simple text table that can also be opened in spreadsheet software. This module uses Python's built-in `csv` module.

#### Constants and attributes

| Name | Meaning |
|---|---|
| `IMPORT_FILE` | Module-level default path to `products_import.csv`. |
| `REPORT_FILE` | Module-level default path to `low_stock_report.csv`. |
| `CsvFiles.LOW_STOCK_LIMIT` | Class attribute set to `10`. Products with stock of 10 or fewer are low-stock. |
| `CsvFiles.REQUIRED_COLUMNS` | Class attribute containing `code`, `name`, `price`, `category`. |
| `self.data` | Shared `StoreData` object. |
| `self.import_file` | Import file path inside the chosen data folder. |
| `self.report_file` | Report file path inside the chosen data folder. |

#### Methods

| Method | What it does / returns |
|---|---|
| `__init__(data, data_folder=DATA_FOLDER)` | Stores shared data and constructs import/export paths. |
| `check_row(row)` | Static method. Cleans text values, normalizes code, defaults a blank category to General, checks nonempty code/name and a numeric positive price. Returns a dictionary of cleaned details. |
| `import_products(path=None)` | Reads a CSV file, checks required columns, validates each row and adds or updates product objects. Returns `(imported_count, errors_list)`. Uses the default import path if none is provided. |
| `import_products_menu()` | Calls import, prints the number of valid rows imported and details of skipped rows, or displays an import error. |
| `get_stock(product)` | Static helper that returns the `stock` key from a report-row dictionary. Used for sorting. |
| `export_low_stock_report(path=None)` | Builds CSV rows from inventory, keeps stock <= 10, sorts lowest stock first, writes CSV and returns the number of exported rows. |
| `export_report_menu()` | Calls export and prints the filename, count and low-stock threshold. |

#### CSV import rules

- All four required columns must be present. Missing a required column prevents the import from starting.
- A row with a detected invalid value is skipped, and its line number and reason are recorded.
- If the product already exists, the name, price and category are updated. Stock is not changed.
- A new product starts with stock `0`. Use Add Stock when goods arrive.
- The import counter counts successfully processed rows, not necessarily distinct product codes.
- `csv.DictReader` treats values as text; the code converts price using `float()`.
- Menu option 12 saves the resulting inventory through `Storage`; the import method itself does not save JSON.

#### CSV export rules

The export takes a snapshot of current stock. The output columns are `code,name,stock,category`. It does not include prices. The report is overwritten when exported again, and a header is written even if there are no low-stock products. `csv.DictWriter` writes dictionary rows in the correct column order.

### 5.12 `compare_order_item.py` — compare the old and class-based calculation

**Class:** `OrderItemComparison`

This is a learning script, not a menu feature. It demonstrates the ideas taught in `theory.md`. The class has one method, `run()`, and no custom constructor.

| Step inside `run()` | What it demonstrates |
|---|---|
| 1. Create objects | Creates a Mouse item and a USB Cable item, then prints their attributes. |
| 2. Compare results | Compares `Money.to_money(price) * quantity` against `OrderItem(...).line_total()` for four products. Prints whether they match. |
| 3. Invalid quantity | Tries to create an item with zero quantity and catches `ValueError`. |
| 4. Change one object | Sets the mouse quantity to 4, showing that the cable object's quantity is unaffected. |
| 5. To dictionary | Prints `cable.to_dict()` to show a JSON-compatible record. |

The four comparison items are Mouse (2 × 500), USB Cable (3 × 200), Laptop (1 × 55999.99), and Keyboard (4 × 1199.50). Both calculation approaches should produce the same result for each one.

Run it with `python compare_order_item.py`. The entry point calls `OrderItemComparison().run()`. It creates practice objects only and does not write data files.

### 5.13 `calculation_checks.py` — money and order practice

**Class:** `CalculationChecks`

This learning script contains one method, `run()`, which creates `self.app = InventoryApp()` for temporary practice data. It does not load existing inventory or save practice orders to disk.

| Step inside `run()` | What it demonstrates |
|---|---|
| 1. Float vs Decimal | Compares `0.1 + 0.2` and `1.10 * 3` with Decimal calculations. |
| 2. Money helper | Converts 499.99, 500 and 12.345 using `Money.to_money()`. |
| 3. Quantity checks | Checks 3, 0 and -2 with the validation helper; demonstrates that `int()` rejects text `2.5` and `abc`. |
| 4. Order total | Creates practice Mouse and USB Cable products, adds 2 mice and 3 cables to a draft and checks that the total is `1600.00`. |
| 5. Saved price | Changes the catalog mouse price from 500 to 550. Checks that the saved draft price remains `500.00` and the total remains `1600.00`. |

Run `python calculation_checks.py`. The script calls `CalculationChecks().run()`. This is a printed demonstration, not a formal automated pytest test suite.

### 5.14 `file_practice.py` — practice handling files

**Class:** `FilePractice`

The class has a single `run()` method. It imports `DATA_FOLDER` and `Storage`, then calls `Storage.read_json_file()` for three situations:

| Situation | Expected result with the supplied archive |
|---|---|
| Good file: `products.json` | Loads the dictionary and prints the number of products. The supplied file has five products. |
| Missing file: `missing.json` | Prints a missing-file message and returns the supplied empty dictionary `{}`. This file is intentionally absent. |
| Damaged file: `broken_products.json` | Raises `ValueError` because the file is not valid JSON. The script catches it and prints a damaged-file message. |

Run `python file_practice.py`. It reads files without writing or fixing them. The broken file is intentionally included for practice, so an error from that file is expected.

---

## 6. Data files explained

The following examples and counts describe the files supplied in `day13_oop.zip`. The contents will change as you use the application.

### 6.1 `data/products.json` — saved inventory

JSON (JavaScript Object Notation) is a text format for storing structured data. This file is a JSON object whose keys are product codes. Each value contains name, price, stock and category.

The archive contains these five products:

| Code | Name | Price (Rs) | Stock | Category |
|---|---|---:|---:|---|
| PR101 | Laptop | 55000 | 10 | Electronics |
| PR102 | Mouse | 500 | 50 | Accessories |
| PR103 | Keyboard | 1200 | 30 | Accessories |
| PR104 | Monitor | 12000 | 15 | Electronics |
| PR105 | USB Cable | 200 | 19 | Accessories |

Example record from the file:

```json
{
    "PR102": {
        "name": "Mouse",
        "price": 500,
        "stock": 50,
        "category": "Accessories"
    }
}
```

When loaded, `Storage` creates a `Product` object from each record. When saved, the object's `to_dict()` method provides the value and the product code remains the dictionary key.

### 6.2 `data/orders.json` — saved confirmed order history

This file contains a JSON array (list) of confirmed order records. In the supplied archive there is one record, for a USB Cable purchased on December 10, 2026:

```json
[
    {
        "order_id": 1001,
        "order_date": "2026-12-10",
        "product_code": "PR105",
        "product_name": "USB Cable",
        "quantity": 1,
        "returned_quantity": 0,
        "unit_price": 200,
        "discount": 0.0,
        "total": 200.0,
        "status": "Completed"
    }
]
```

The stored stock of 19 USB cables is consistent with the example of a sale of one unit from an initial stock of 20. On startup, the program reads the saved stock directly; it does not subtract the order quantity again. Cancelling or returning this order changes both the relevant stock and order record. It does not remove the order from history.

### 6.3 `data/draft_orders.json` — saved multi-product drafts

The supplied file is `[]`, meaning no drafts are saved yet. Once you create a draft, it may contain a record like the following (illustrative, not an existing saved record):

```json
[
    {
        "order_id": "D1001",
        "created_at": "2026-12-10 10:30:00",
        "status": "Draft",
        "items": [
            {
                "code": "PR102",
                "name": "Mouse",
                "unit_price": "500.00",
                "quantity": 2,
                "line_total": "1000.00"
            },
            {
                "code": "PR105",
                "name": "USB Cable",
                "unit_price": "200.00",
                "quantity": 3,
                "line_total": "600.00"
            }
        ],
        "total": "1600.00"
    }
]
```

Notice that prices and totals are strings. `Decimal` values are converted to strings for JSON, then converted back to Decimal by `OrderItem` on loading. The saved `line_total` and draft `total` fields are not trusted as the source of the calculation: the methods recompute them from the stored item prices and quantities.

### 6.4 `data/products_import.csv` — sample catalog import

This file is the default input for menu option 12.

```csv
code,name,price,category
PR101,Laptop,56000,Electronics
PR106,Webcam,2500,Accessories
PR107,,1500,Accessories
PR108,Speaker,abc,Electronics
PR109,Headphones,1500,Accessories
```

If you import it into the unmodified sample inventory:

| Row | What happens |
|---|---|
| PR101 | Existing Laptop price becomes Rs 56,000; stock stays 10. |
| PR106 | New Webcam is added with stock 0. |
| PR107 | Skipped because its name is empty (CSV line 4). |
| PR108 | Skipped because `abc` cannot be converted to a price (CSV line 5). |
| PR109 | New Headphones are added with stock 0. |

Expected result: 3 imported rows, 2 skipped rows, and 7 products in inventory. Import does not delete products absent from the CSV.

### 6.5 `data/low_stock_report.csv` — output report

The supplied file contains:

```csv
code,name,stock,category
PR101,Laptop,10,Electronics
```

Menu option 13 regenerates this file using the current inventory. If you import the sample CSV before exporting, Webcam and Headphones will also qualify with stock 0. The two zero-stock products will appear before the Laptop with stock 10.

### 6.6 `data/bad_columns.csv` — practice for missing CSV columns

```csv
code,name,category
PR110,Tablet,Electronics
```

This file intentionally has no `price` column. It is not the default import file. To try it without modifying the real inventory, run the following from the `code/` directory in a Python session:

```python
from main import InventoryApp
from storage import DATA_FOLDER

app = InventoryApp()
try:
    app.csv_files.import_products(DATA_FOLDER / "bad_columns.csv")
except ValueError as error:
    print(error)  # Missing column: price
```

### 6.7 `data/broken_products.json` — practice for damaged JSON

This file deliberately contains incomplete JSON. It is not the real inventory file. `file_practice.py` uses it to demonstrate a JSON-reading error. There is no need to fix or delete it for the normal application to run.

---

## 7. Other project files

### `day13/theory.md`

The original learning material for Day 13, unchanged from the initial repository. It explains what classes and objects are, `__init__`, `self`, attributes, methods, creating multiple objects, reusing money and quantity functions, comparing the previous calculation with `OrderItem.line_total()`, and converting objects into dictionaries.

The theory's main goal is to introduce `OrderItem`; the updated application expands that lesson to products, managers, storage and reporting. The theory still shows the earlier helper function names. The updated `money.py` and `validation.py` retain compatible aliases so these examples remain useful. Some theory snippets are simplified illustrations, not the complete implementation.

The final section of the theory includes a Git exercise to commit and push the class and updated order code.

### `code/README.md`

A short project introduction containing the file map, setup instructions, object architecture, an example of using objects without the menu, and commands to run the practice scripts. This longer guide provides the detailed explanation behind that README.

### `code/requirements.txt`

The file contains one dependency:

```text
pytest
```

`pytest` is a Python testing tool. The application itself uses the standard library and does not import pytest. There are no `test_*.py` files in this archive; the three practice scripts are demonstrations rather than a formal test suite. Installing the requirements prepares the environment for potential pytest exercises.

### `code/.gitignore`

This hidden text file tells Git which generated or local files to ignore:

```gitignore
__pycache__/
.venv/
.vscode/
*.tmp
```

`__pycache__/` stores Python's compiled cache files, `.venv/` is a virtual environment, `.vscode/` contains editor settings, and `*.tmp` matches temporary files created during saving. These are not essential project source files. The current ignore file does not exclude JSON or CSV data files.

---

## 8. All 16 menu options

| No. | Menu option | Method called by `InventoryApp.run()` | Changes data? |
|---:|---|---|---|
| 1 | Display All Products | `self.products.display_products()` | No |
| 2 | Search Product | `self.products.search_product_menu()` | No |
| 3 | Add New Product | `self.products.add_product_menu()` | Yes, inventory |
| 4 | Update Product Details | `self.products.update_product_menu()` | Yes, inventory |
| 5 | Place Customer Order | `self.orders.order_menu()` | Yes, inventory and order history |
| 6 | View Order History | `self.orders.order_history_menu()` | No |
| 7 | Cancel Customer Order | `self.orders.cancel_order_menu()` | Yes, inventory and order history |
| 8 | Return Ordered Product | `self.orders.return_product_menu()` | Yes, inventory and order history |
| 9 | Delete Product | `self.products.delete_product_menu()` | Yes, inventory |
| 10 | Generate Sales Report | `self.reports.sales_report_menu()` | No |
| 11 | Add Stock | `self.products.add_stock_menu()` | Yes, inventory |
| 12 | Import Products (CSV) | `self.csv_files.import_products_menu()` | Yes, inventory |
| 13 | Export Low-Stock Report (CSV) | `self.csv_files.export_report_menu()` | Writes CSV only |
| 14 | Create Draft Order | `self.drafts.draft_order_menu()` | Yes, drafts only |
| 15 | View Draft Orders | `self.drafts.view_draft_orders_menu()` | No |
| 16 | Exit | Prints farewell and breaks the loop | No additional save |

After each menu choice that may change inventory, orders or drafts, `Storage.save_data()` writes all three JSON files, not just the changed file. These writes are performed by `main.py`, not by the managers themselves. This is why calling a manager directly in a practice script can change an object without affecting saved files.

---

## 9. Complete application workflows

### Workflow A: starting the program

```text
python main.py
    → InventoryApp()
    → StoreData() and manager objects created
    → InventoryApp.run()
    → Storage.load_data()
    → Product / Order / DraftOrder objects restored
    → Main menu displayed
```

### Workflow B: adding a new product

```text
User selects option 3
    → ProductManager.add_product_menu()
    → Validator methods read price and stock
    → ProductManager.add_product(...)
    → Business rules checked
    → Product object created
    → Stored in StoreData.inventory
    → Success message
    → main.py calls Storage.save_data()
```

### Workflow C: placing a customer order

```text
User selects option 5
    → OrderManager.order_menu()
    → Validator reads quantity and discount
    → OrderManager.place_order(...)
    → ProductManager.find_product(code)
    → Validator.check_quantity(product, quantity)
    → Check discount range
    → OrderManager.calculate_total(...)
    → Create Order object with status Completed
    → Product.remove_stock(quantity)
    → Append to StoreData.order_history
    → Print receipt
    → Storage.save_data()
```

The validation steps occur before stock is reduced. The stock object used here is the same one displayed in option 1.

### Workflow D: returning a product and cancelling an order

Consider a fresh example with 50 mice priced at Rs 500. A customer buys 4 at a 10% discount, returns one, and later cancels the rest.

| Action | Stock | Returned quantity recorded | Order status | Revenue from this order |
|---|---:|---:|---|---:|
| Before purchase | 50 | — | — | 0 |
| Purchase 4 | 46 | 0 | Completed | 1800 |
| Return 1 | 47 | 1 | Completed | 1350 |
| Cancel remaining 3 | 50 | 1 | Cancelled | 0 |

When cancelling, the system restores only `quantity - returned_quantity`, so the one unit previously returned is not added to stock twice. The order's original total stays Rs 1,800. The status and returned count tell the report how to interpret it. The cancelled units are not recorded as additional returns; `returned_quantity` remains 1.

### Workflow E: creating a draft

```text
User selects option 14
    → DraftOrderManager.draft_order_menu()
    → DraftOrderManager.create_draft_order()
    → DraftOrder object with ID D1001 (if first draft)
    → Enter product code and quantity
    → ProductManager.find_product(code)
    → OrderItem constructor validates quantity and copies price
    → DraftOrder.add_item(item)
    → Repeat until product code is blank
    → Calculate grand total, or remove draft if empty
    → Storage.save_data()
```

No real sale is created, no stock is deducted, and no draft is added to confirmed order history.

### Workflow F: importing and exporting CSV

```text
Option 12 → CsvFiles.import_products_menu()
          → CsvFiles.import_products()
          → Read CSV header and rows
          → CsvFiles.check_row(row)
          → Update existing Product / create new Product
          → Print import count and errors
          → Storage.save_data()

Option 13 → CsvFiles.export_report_menu()
          → CsvFiles.export_low_stock_report()
          → Build rows from current Product objects
          → Keep stock <= 10, sort by stock
          → Write low_stock_report.csv
```

---

## 10. Business rules and calculations

| Feature | Rule in the current code |
|---|---|
| Product code | Nonempty, normalized to uppercase and unique when adding a product. |
| Product name | Cannot be blank when adding, updating or importing. |
| Product price | Must be positive in normal product operations. |
| Initial stock | Must be a nonnegative integer when entered through the menu. |
| Stock received | Must be positive. |
| Confirmed order quantity | Positive, cannot exceed available stock. |
| Discount | From 0% to 100%, inclusive. |
| Confirmed order total | `price * quantity - (price * quantity * discount / 100)`. |
| Draft line total | `Decimal unit_price * quantity`. |
| Draft total | Sum of all line totals. |
| Partial return | Restore returned units; keep status Completed until all units are returned. |
| Full return | Restore the remaining units and set status Returned. |
| Cancellation | Allowed only for completed orders; restore units not previously returned. |
| Revenue after returns | For completed orders: original total × remaining quantity / original quantity. |
| Delete product | Cannot delete while there is a confirmed order with status Completed for that product. |
| Low stock | Stock <= 10, including zero. |
| CSV import | New product starts at stock 0; existing product keeps current stock. |
| Draft | No discount, no stock reservation, no completed sale. Empty drafts are removed through the menu. |

### Confirmed order vs. draft order

| Feature | Confirmed `Order` | `DraftOrder` |
|---|---|---|
| ID example | `1001` (integer) | `D1001` (string) |
| Product types per record | One | Multiple lines |
| Price type | Original numeric price, typically int or float | Decimal, two decimal places per unit |
| Reduces stock | Yes | No |
| Checks stock availability | Yes | No |
| Supports discounts | Yes | No |
| Supports returns/cancellation | Yes | No menu feature for this |
| Included in sales report | Yes, according to status | No |
| Saved file | `orders.json` | `draft_orders.json` |
| Can be converted into a confirmed sale | Already confirmed | Not implemented |

### Why save a product's name and price in an order?

Imagine selling a mouse for Rs 500 today, then increasing its catalog price to Rs 550 tomorrow. The original customer should not suddenly owe Rs 50 extra. Both `Order` and `OrderItem` keep the name and price that were used when they were created, so later catalog updates do not rewrite history.

---

## 11. How to set up and run

Use Python 3.10 or newer because the source uses type annotations such as `Product | None`.

Extract `day13_oop.zip`, then open a terminal in its `day13/code/` directory:

```bash
cd day13/code
python main.py
```

The built-in Python modules are sufficient to run the application. If your system uses the command `python3`, use it instead of `python`.

For a separate development environment (optional):

```bash
python -m venv .venv
```

Activate the environment on Windows (Command Prompt):

```bat
.venv\Scripts\activate.bat
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Then install the listed development dependency and run:

```bash
python -m pip install -r requirements.txt
python main.py
```

### Useful practice commands

| Command | Purpose |
|---|---|
| `python main.py` | Start the full application. |
| `python compare_order_item.py` | Learn objects and compare old/new calculations. |
| `python calculation_checks.py` | Learn money conversion, quantity checks and saved prices. |
| `python file_practice.py` | Learn valid, missing and damaged JSON handling. |
| `python storage.py` | Print the count of loaded records. |
| `python products.py` | Display a fresh, empty inventory. |

Other modules mainly define classes. They are imported and used by the application rather than being independent interactive programs.

---

## 12. Hands-on object-based example

This example uses the real classes without the interactive menu. It starts with a fresh `InventoryApp` and intentionally does not save any files. You can paste it into a Python session opened inside the `code/` directory.

```python
from main import InventoryApp

# 1. Create the application and its shared objects.
app = InventoryApp()

# 2. Add two products to the temporary inventory.
app.products.add_product("PR102", "Mouse", 500, 50, "Accessories")
app.products.add_product("PR105", "USB Cable", 200, 20, "Accessories")

# 3. Find an actual Product object.
mouse = app.products.find_product("PR102")
print(mouse.name)   # Mouse
print(mouse.stock)  # 50

# 4. Place a confirmed order.
order = app.orders.place_order("PR102", 2, 10)
print(order.order_id)  # 1001
print(order.total)     # 900.0
print(mouse.stock)     # 48

# 5. Return one unit.
remaining = app.orders.return_product(order.order_id, 1)
print(remaining)     # 1
print(mouse.stock)   # 49
print(order.status) # Completed

# 6. Create a draft with multiple products.
draft = app.drafts.create_draft_order()
app.drafts.add_item_to_draft(draft, "PR102", 2)
app.drafts.add_item_to_draft(draft, "PR105", 3)
print(draft.calculate_order_total())  # 1600.00
print(mouse.stock)                   # 49 (draft does not change stock)

# 7. Update the current catalog price.
app.products.update_product("PR102", "Mouse", 550, "Accessories")
print(mouse.price)                    # 550
print(draft.items[0].unit_price)       # 500.00
print(draft.calculate_order_total())  # 1600.00

# 8. Generate a report from confirmed orders.
report = app.reports.generate_sales_report()
print(report["total_items_sold"])  # 1
print(report["total_revenue"])    # 450.0

# 9. Cancel the rest of the confirmed order.
app.orders.cancel_order(order.order_id)
print(mouse.stock)    # 50
print(order.status)   # Cancelled
```

The `mouse` variable continues to reference the same product stored in the shared inventory. This is why stock changes performed through `OrderManager` are visible through `mouse.stock` without searching again.

### If you want to work with real stored data

```python
from main import InventoryApp

app = InventoryApp()
app.storage.load_data()
# Make your intended changes through app.products / app.orders / app.drafts.
# Only when you want to persist those changes:
app.storage.save_data()
```

Be careful: calling `save_data()` on a fresh, empty `InventoryApp` without first loading the existing records will overwrite the default JSON files with its current collections. For experiments, keep the data in memory or use a separate existing practice data directory.

---

## 13. Error handling and current limitations

### How the code handles errors

| Error type | Typical situation | What happens |
|---|---|---|
| `ValueError` | Invalid quantity, price, discount, duplicate code, malformed JSON, or invalid saved record | The relevant menu or startup code prints an error. Numeric input helpers usually ask again. |
| `KeyError` | Missing product or order | The product/order/draft menu catches it and shows the reason. |
| `json.JSONDecodeError` | JSON text is malformed | Storage converts it to ValueError. The application stops during normal startup to avoid overwriting the damaged file. |
| Other `Exception` | An unexpected problem during menu handling | `InventoryApp.run()` prints an unexpected application error and normally continues displaying the menu. |

`try` means attempt an operation; `except` defines what to do if an expected error occurs; `raise` creates an exception when a rule fails. Validation is normally performed before a business action modifies stock.

### Current limitations (not new features)

The following observations describe the implementation as supplied. They are useful to understand the difference between a beginner-friendly learning project and a larger production system.

- The code has public attributes and low-level methods that do not validate every value. Use the manager methods for ordinary operations instead of directly changing stock or return counts.
- The integer and price type hints do not enforce types. In particular, the quantity validators check positivity/availability rather than independently ensuring an integer in direct calls. Menu input conversion rejects fractional text. Float price and discount validation also does not explicitly reject NaN or infinity.
- Drafts can be saved and viewed, but not edited, cancelled or converted to confirmed multi-product orders through the menu. Drafts do not reserve stock.
- Confirmed orders use the original float-based arithmetic. Draft calculations use Decimal. Sales reports round revenue for display, not every stored confirmed-order amount.
- JSON loading handles malformed text and many invalid record structures, but it is not a complete schema or business-rule validation system. It does not check every field's type, valid range, or uniqueness.
- The three JSON files are saved separately. The temporary-file approach protects individual writes better, but a failure partway through saving can leave the files out of sync. There is no database transaction or automatic rollback.
- CSV import handles expected invalid values and missing columns. A malformed row with missing individual cells can raise a different exception instead of being reported as a skipped row.
- The CSV export is a snapshot. It is not updated automatically when stock changes; run option 13 again to refresh it.
- No user accounts, customers, authentication, tax calculation, payment integration, database, web interface, or simultaneous multi-user editing are implemented.
- The included practice scripts print checks, but the archive has no formal automated test suite despite listing pytest in its requirements.

These points do not change the main purpose: learning how to organize a working store management application with Python classes and objects.

---

## 14. Recommended learning order and practice

You do not need to understand every file at once. Read the project in this order:

1. `theory.md` — understand class, object, constructor, attribute, method and `self`.
2. `money.py` and `validation.py` — understand reusable static helpers.
3. `order_item.py` — learn how a simple object stores data and calculates its own total.
4. `compare_order_item.py` — see multiple objects and compare the previous calculation with the class method.
5. `data.py` and `products.py` — understand shared collections and how ProductManager operates on Product objects.
6. `orders.py` — follow the stock deduction, order creation, returns and cancellations.
7. `draft_orders.py` and `calculation_checks.py` — understand how one object contains multiple other objects.
8. `reports.py` — understand calculations based on existing orders.
9. `storage.py` and `file_practice.py` — understand how objects become saved JSON and are loaded again.
10. `csv_files.py` — understand external CSV import/export and shared product objects.
11. `main.py` — see how everything connects and runs as one application.

### Suggested practice tasks

- Create two Product objects and add stock to one; verify the other is unchanged.
- Create a draft with two products and calculate its total by hand, then compare with the program.
- Place a confirmed order, return part of it and check the report.
- Try placing an order for more stock than is available, and verify that stock is unchanged.
- Cancel a partially returned order, and check that stock is restored exactly once.
- Run the sample CSV import and export; compare the stock and product details before and after.
- Load an object, inspect its `to_dict()` result, and create another object using `from_dict()`.
- Try the good, missing and broken files using `file_practice.py`.

Use temporary objects or a backup of the sample data for experiments involving changes.

### Final summary

The most important relationship in the entire project is:

```text
InventoryApp connects managers.
Managers share one StoreData object.
StoreData contains Product, Order and DraftOrder objects.
DraftOrder contains OrderItem objects.
Validator checks inputs and Money converts draft prices.
Storage saves and restores objects using JSON.
CsvFiles exchanges product data with spreadsheets.
SalesReport reads orders to calculate actual sales.
```

Once you understand this relationship, the rest of the source becomes much easier to follow. Start with one small object, then see how multiple objects work together to complete a real task. That is the central lesson of this class-based project.
