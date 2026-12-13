# Day 14: Test Your Python Code

## Today's Topics

1. What are we building today?
2. What is testing? Why do we test?
3. Write simple tests with `pytest`
4. Assertions: compare expected and actual results
5. Test normal inputs, invalid inputs, and limit values
6. Fixtures: provided test setup helpers
7. Temporary files: test file loading safely
8. Find and fix a bug with tests
9. Important terms

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

Until now, we checked our code by **running the program and looking** at the output.
Our project now has **many files and many features**. Checking everything by hand after every change is **slow**, and it is easy to **miss something**.

Today, we will:
1. Write **automatic tests** for:
   - **quantity checks**
   - **price conversion** (`Money.to_money`)
   - **order totals**
   - **catalog loading** (JSON files with the `Storage` class)
2. **Find and fix a sample bug**, then run the tests again.
3. Add **instructions for running tests** to the README.

---

## 2. What Is Testing?

A **test** is a small piece of code that **checks if other code gives the right answer**.

```
 Test:  "Money.to_money(500) should give 500.00"
           │
           ▼
   Run Money.to_money(500)  ──►  500.00  ──►  ✅ PASS
                      ──►  500.0   ──►  ❌ FAIL
```

### Why Test?

| Without tests | With tests |
|---|---|
| Run the program and check by eye | One command checks **everything** |
| Takes many minutes | Takes **a second** |
| Easy to miss a broken feature | A broken feature shows **FAILED** |
| Afraid to change code | Change code **with confidence** |

> **Think of tests like a checklist** a pilot uses before every flight: same checks, every time, nothing forgotten.

---

## 3. Write Simple Tests with `pytest`

**`pytest`** is a popular package for testing Python code.
We already added it to **`requirements.txt`** on Day 9.

```bash
pip install -r requirements.txt
```

### Rules for `pytest`

| Rule | Example |
|---|---|
| Put tests in a **`tests`** folder | `tests/` |
| Test file names start with **`test_`** | `tests/test_money.py` |
| Test function names start with **`test_`** | `def test_to_money_whole_number():` |

### Let Tests Find Our Files: `pytest.ini`

Our test files are inside the `tests` folder, but our classes (`Money` in `money.py`, `Validator` in `validation.py`...) are in the **project folder**.
A small settings file in the **project folder** (the `code` folder) tells pytest where to look:

**`pytest.ini`**
```ini
[pytest]
pythonpath = .
testpaths = tests
```

| Setting | Meaning |
|---|---|
| `pythonpath = .` | Tests can import our files from the project folder (`.` means "this folder") |
| `testpaths = tests` | Look for tests in the `tests` folder |

### Your First Test

**`tests/test_money.py`**
```python
from decimal import Decimal

from money import Money


def test_to_money_whole_number():
    assert Money.to_money(500) == Decimal("500.00")
```

### Run the Tests

Run this in the **project folder** (the `code` folder):

```bash
pytest
```

**Output:**
```
tests/test_money.py .                                 [100%]
======================= 1 passed in 0.02s =======================
```

| Command | What it does |
|---|---|
| `pytest` | Run all tests |
| `pytest -v` | Run all tests and show **each test name** (`-v` means verbose) |
| `pytest tests/test_money.py` | Run the tests in **one file** |

| Symbol | Meaning |
|---|---|
| `.` or `PASSED` | ✅ The test passed |
| `F` or `FAILED` | ❌ The test failed |

---

## 4. Assertions: Compare Expected and Actual Results

**`assert`** checks that something is **True**.

```python
assert actual == expected
```

- If it is **True** → nothing happens, the test **passes** ✅
- If it is **False** → the test **fails** ❌ and pytest shows both values

```python
from decimal import Decimal

from order_item import OrderItem


def test_line_total():
    item = OrderItem("PR102", "Mouse", 500, 2)

    actual = item.line_total()
    expected = Decimal("1000.00")

    assert actual == expected
```

### When a Test Fails

```
    def test_line_total():
        item = OrderItem("PR102", "Mouse", 500, 2)
>       assert item.line_total() == Decimal("1200.00")
E       AssertionError: assert Decimal('1000.00') == Decimal('1200.00')
```

> pytest shows the **actual** value (`1000.00`) and the **expected** value (`1200.00`), and the **line** that failed.

### A Good Test Follows 3 Steps

| Step | Meaning | Example |
|---|---|---|
| **1. Arrange** | Prepare the data | `item = OrderItem("PR102", "Mouse", 500, 2)` |
| **2. Act** | Run the code being tested | `actual = item.line_total()` |
| **3. Assert** | Check the result | `assert actual == Decimal("1000.00")` |

---

## 5. Test Normal Inputs, Invalid Inputs, and Limit Values

Good tests check **three kinds** of input:

| Kind | Meaning | Example for quantity |
|---|---|---|
| **Normal** | Usual, correct values | `3` |
| **Invalid** | Wrong values that must be **rejected** | `-2`, `abc` |
| **Limit** | Values **at the edge** of what is allowed | `1` (smallest allowed), `0` (just outside) |

> **Bugs love limits!** Mistakes like `<` instead of `<=` only show up **at the edge**.

### Test a Normal Input

Our quantity checks are **methods of the `Validator` class**: `Validator.check_order_quantity()` and `Validator.check_quantity()`.

```python
from validation import Validator


def test_quantity_normal():
    Validator.check_order_quantity(3)        # no error means the test passes
```

### Test an Invalid Input: `pytest.raises`

When code **should raise an error**, use **`pytest.raises`**:

```python
import pytest


def test_quantity_negative_is_rejected():
    with pytest.raises(ValueError):
        Validator.check_order_quantity(-2)
```

> Read it as: **"I expect a `ValueError` inside this block."**
> If the error **happens** → ✅ pass. If **no error** happens → ❌ fail.

### Test the Limits

```python
def test_quantity_one_is_allowed():
    Validator.check_order_quantity(1)          # smallest allowed value


def test_quantity_zero_is_rejected():
    with pytest.raises(ValueError):
        Validator.check_order_quantity(0)      # just outside the allowed values
```

```
          ❌      ❌      ✅      ✅
  ...    -1       0       1       2     ...
                  ▲       ▲
           just outside   smallest allowed
                 (limits: test both!)
```

### Test the Stock Limit

`Validator.check_quantity(product, quantity)` checks that there is **enough stock**. The limit is the stock itself:

```python
def test_quantity_equal_to_stock_is_allowed(sample_product):
    Validator.check_quantity(sample_product, 50)       # exactly the stock (50): allowed


def test_quantity_more_than_stock_is_rejected(sample_product):
    with pytest.raises(ValueError):
        Validator.check_quantity(sample_product, 51)   # one more than the stock: rejected
```

> `sample_product` is a **fixture**. We learn about fixtures in the next section.

---

## 6. Fixtures: Provided Test Setup Helpers

Many tests need the **same starting data**, like a sample product. Writing it again in every test is repetitive.

A **fixture** is a function that **prepares data for tests**.

```python
import pytest

from products import Product


@pytest.fixture
def sample_product():
    """A sample Product object for tests."""
    return Product("PR102", "Mouse", 500, 50, "Accessories")


def test_product_stock(sample_product):
    assert sample_product.stock == 50
```

| Part | Meaning |
|---|---|
| `@pytest.fixture` | Marks the function as a fixture (this line is called a **decorator**) |
| `def sample_product():` | The fixture: returns the starting data (here, a `Product` object) |
| `def test_product_stock(sample_product):` | Write the fixture's **name as a parameter**; pytest passes in the data |

> Each test gets a **fresh, new object**. Changing it in one test does **not** affect other tests.

### A Fixture That Builds the Whole App

Our program is built from objects that work together inside **`InventoryApp`**.
A fixture can build a **complete app** for a test, with a few practice products:

```python
from main import InventoryApp


@pytest.fixture
def app(tmp_path):
    """An InventoryApp with two practice products, using a temporary data folder."""
    app = InventoryApp(data_folder=tmp_path)
    app.products.add_product("PR102", "Mouse", 500, 50, "Accessories")
    app.products.add_product("PR105", "USB Cable", 200, 20, "Accessories")
    return app


def test_saved_price_does_not_change(app):
    order = app.drafts.create_draft_order()
    item = app.drafts.add_item_to_draft(order, "PR102", 2)

    app.products.find_product("PR102").price = 550      # the catalog price changes

    assert item.unit_price == Decimal("500.00")         # the order keeps the old price
```

> Tests use the app **the same way the program does**: `app.products`, `app.drafts`, and so on.
> `tmp_path` (next section) means this app **never touches** the real `data` folder.

### Where to Put Shared Fixtures: `conftest.py`

Fixtures in **`tests/conftest.py`** can be used by **every test file**, with **no import needed**.
pytest finds this file automatically.

Our project provides three fixtures in `tests/conftest.py`:

| Fixture | Gives the test |
|---|---|
| `sample_product` | A `Product` object: Mouse, Rs 500, stock 50 |
| `app` | An `InventoryApp` with 2 practice products, using a temporary data folder |
| `products_file` | A temporary `products.json` file with 2 products |

---

## 7. Temporary Files: Test File Loading Safely

Testing file loading with our **real** `data/products.json` is risky: a test could **change or delete real data**.

pytest gives a built-in fixture called **`tmp_path`**: a **new, empty, temporary folder** for each test. It is cleaned up automatically.

```python
import json

from storage import Storage


def test_load_good_file(tmp_path):
    # Arrange: create a temporary JSON file
    path = tmp_path / "products.json"
    path.write_text(json.dumps({"PR101": {"name": "Laptop"}}), encoding="utf-8")

    # Act
    products = Storage.read_json_file(path, {})

    # Assert
    assert products["PR101"]["name"] == "Laptop"
```

| Code | Meaning |
|---|---|
| `tmp_path` | A temporary folder (a `Path`, like on Day 10) |
| `tmp_path / "products.json"` | A file path inside the temporary folder |
| `path.write_text(...)` | Write text into the file (a short way, without `with open`) |

### Test Missing and Damaged Files

```python
def test_missing_file_gives_empty_data(tmp_path):
    products = Storage.read_json_file(tmp_path / "missing.json", {})
    assert products == {}


def test_damaged_file_is_rejected(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{ not valid json", encoding="utf-8")

    with pytest.raises(ValueError):
        Storage.read_json_file(path, {})
```

### Test Saving and Loading Objects

`Storage` turns `Product` objects into JSON (`to_dict()`) and back (`from_dict()`).
A test can **save** objects to a temporary folder, **load** them into a new `StoreData`, and check they come back correctly:

```python
from data import StoreData
from products import Product


def test_save_then_load(tmp_path, sample_product):
    data = StoreData()
    data.inventory["PR102"] = sample_product
    Storage(data, tmp_path).save_data()            # save to the temporary folder

    new_data = StoreData()
    Storage(new_data, tmp_path).load_data()        # load into a new, empty StoreData

    loaded = new_data.inventory["PR102"]
    assert isinstance(loaded, Product)             # it is a Product object again
    assert loaded.name == "Mouse"
    assert loaded.stock == 50
```

| Code | Meaning |
|---|---|
| `Storage(data, tmp_path)` | A `Storage` object that uses the **temporary** folder |
| `isinstance(loaded, Product)` | `True` if `loaded` is a `Product` object |

> Our real `data` folder is **never touched**. ✅

---

## 8. Find and Fix a Bug with Tests

### The Sample Bug

Someone changed `Validator.check_order_quantity` in `validation.py`, and made a small mistake:

```python
class Validator:
    ...

    @staticmethod
    def check_order_quantity(quantity: int) -> None:
        if quantity < 0:                       # ❌ bug: should be <= 0
            raise ValueError("Quantity must be a positive whole number.")
```

The program still **runs**. Nobody notices, until an order with **0 units** is saved.

### The Test Finds It

```
$ pytest
...
FAILED tests/test_orders.py::test_order_item_rejects_zero_quantity - Failed: DID NOT RAISE <class 'ValueError'>
FAILED tests/test_validation.py::test_quantity_zero_is_rejected - Failed: DID NOT RAISE <class 'ValueError'>
=================== 2 failed, 17 passed in 0.05s ===================
```

The **limit tests** for `0` failed. `DID NOT RAISE` means: **"I expected an error, but none happened."**

> Two tests failed, because the `OrderItem` class **reuses** `Validator.check_order_quantity` in its `__init__` (Day 13). One bug, two places affected.

### Fix It and Run the Tests Again

```python
        if quantity <= 0:                      # ✅ fixed
```

```
$ pytest
=================== 19 passed in 0.04s ===================
```

### The Testing Cycle

```
 Write tests ──► Run pytest ──► FAILED? ──► Fix the code ──► Run pytest again
                     │                                            │
                     └──────────── All PASSED ✅ ◄─────────────────┘
```

> **Always run the tests again after a fix**, to make sure the fix works **and** nothing else broke.

### Instructions for Running Tests (README)

````markdown
## Run Tests

```bash
pip install -r requirements.txt
pytest -v
```
````

---

## 9. Important Terms

| Term | Simple Meaning |
|---|---|
| **Test** | Code that checks if other code gives the right answer |
| **`pytest`** | A package for writing and running tests |
| **Test file** | A file starting with `test_`, inside the `tests` folder |
| **`assert`** | Checks that something is True; if not, the test fails |
| **Expected result** | The answer the code **should** give |
| **Actual result** | The answer the code **really** gives |
| **Pass / Fail** | The test's result: correct ✅ or wrong ❌ |
| **`pytest.raises`** | Checks that the code raises a specific error |
| **Normal input** | A usual, correct value |
| **Invalid input** | A wrong value that must be rejected |
| **Limit value** | A value at the edge of what is allowed, like `0` and `1` |
| **Fixture** | A helper that prepares data for tests (`@pytest.fixture`) |
| **`conftest.py`** | A file for fixtures shared by all test files |
| **`tmp_path`** | A built-in fixture: a temporary folder for each test |
| **`app` fixture** | Our fixture: a complete `InventoryApp` for a test, with a temporary data folder |
| **`isinstance()`** | Checks if a value is an object of a class: `isinstance(loaded, Product)` |
| **Bug** | A mistake in the code that gives a wrong result |

---

## Today's Hands-On

1. Write tests for:
   - **Quantity checks**: `Validator` methods with normal, invalid, and limit values
   - **Price conversion**: `Money.to_money()`
   - **Order totals**: `OrderItem.line_total()` and `DraftOrder.calculate_order_total()`
   - **Catalog loading**: good, missing, and damaged files with `Storage`, and saving/loading `Product` objects (using `tmp_path`)
2. **Fix the sample bug** found by the tests, and **run the tests again**.
3. Add **instructions for running tests** to the README.

```bash
pytest -v
```

## Today's Git Task

Commit and push:
- ✅ The tests
- ✅ The fixes
- ✅ The instructions for running tests

```bash
git add .
git commit -m "Add pytest tests, fix quantity bug, and add test instructions"
git push
```

---

## Day 14 Summary

- A **test** checks automatically that code gives the right answer.
- **pytest** finds files and functions starting with **`test_`** and runs them with one command: `pytest`.
- **`assert actual == expected`** compares results. **`pytest.raises`** checks that errors happen.
- Test **normal**, **invalid**, and **limit** values. Bugs often hide at the **limits**.
- **Fixtures** prepare shared test data, like a `Product` object or a whole `InventoryApp`. **`tmp_path`** gives a safe temporary folder for file tests.
- **Fix a bug, then run the tests again.**
