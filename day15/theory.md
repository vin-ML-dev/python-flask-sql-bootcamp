# Day 15: Finish the Python Version

## Today's Topics

1. What are we building today?
2. Connect the product catalog, draft orders, and file storage
3. Keep menu code separate from calculations and data checks
4. Improve unclear names and remove repeated code
5. Review changes with `git status` and `git diff`
6. Propose a change with a branch and a pull request
7. Important terms

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

In 14 days, we built many parts: products, orders, files, CSV, draft orders, a class, and tests.
Today is the **last Python day**. We **finish** the Python version, so it is **clean**, **connected**, and **ready to use**.

Today, we will:
1. Run the **complete workflow**: **load products** → **prepare an order** → **save its summary**.
2. **Clean up** the code: clear names, no repeated code, menus separate from calculations.
3. Review our changes with **`git status`** and **`git diff`**.
4. Make **one small improvement** using a **branch** and a **pull request**.

> From **Day 16**, we start storing data in a **database** (SQL). A clean Python version makes that step much easier.

---

## 2. Connect the Product Catalog, Draft Orders, and File Storage

### The Complete Workflow

```
 1. LOAD               2. PREPARE                    3. SAVE
 products.json ──────► draft order ────────────────► order summary file
 Storage.load_data()   DraftOrderManager             OrderSummary
                       + OrderItem objects           (data/summaries/D1001.txt)
```

| Step | What happens | Class (file) |
|---|---|---|
| **1. Load** | Products, orders, and drafts are loaded from JSON files and turned into objects | `Storage` (`storage.py`) |
| **2. Prepare** | Create a draft order and add products | `DraftOrderManager` (`draft_orders.py`), `OrderItem` (`order_item.py`) |
| **3. Save** | Save the order to JSON **and** write a readable **summary** file | `Storage` (`storage.py`), `OrderSummary` (`summaries.py`) |

### How Our Objects Connect

```
 InventoryApp  (main.py: the menu, the only file we run)
   │
   ├── StoreData  (shared by every manager)
   │     ├── inventory:      product code → Product
   │     ├── order_history:  list of Order
   │     └── draft_orders:   list of DraftOrder ── items: list of OrderItem
   │
   ├── ProductManager ── Validator, Money
   ├── OrderManager
   ├── DraftOrderManager
   ├── SalesReport
   ├── Storage ───────────► data/*.json
   ├── CsvFiles ──────────► data/*.csv
   └── OrderSummary (NEW) ► data/summaries/*.txt
```

> `InventoryApp` creates **one** `StoreData` object and gives it to every manager, so they all work with the **same** products and orders.
> Each class has **one job**. `InventoryApp` only **connects** them through the menu.

### Connect the New Class in `InventoryApp`

```python
class InventoryApp:
    def __init__(self, data_folder: Path = DATA_FOLDER):
        self.data = StoreData()
        self.products = ProductManager(self.data)
        self.drafts = DraftOrderManager(self.data, self.products)
        ...
        self.summaries = OrderSummary(self.drafts, data_folder)    # NEW
```

The menu gets a new option: **16. Save Order Summary** (Exit becomes **17**).

### An Order Summary File

A **summary** is a **readable text file** about one order, for example to print or send to a customer.

**`data/summaries/D1001.txt`**
```
ORDER SUMMARY
Order ID: D1001
Created: 2026-12-07 10:30:45
Status: Draft

2 x Mouse @ Rs 500.00 = Rs 1000.00
3 x USB Cable @ Rs 200.00 = Rs 600.00

Total: Rs 1600.00
```

> JSON is for **the program**. A summary text file is for **people**.

---

## 3. Keep Menu Code Separate from Calculations and Data Checks

Our classes have **two kinds** of methods:

| Kind | What it does | Uses `input()` / `print()`? | Example |
|---|---|---|---|
| **Menu method** | Talks to the user | ✅ Yes | `ProductManager.add_stock_menu()` |
| **Logic method** | Calculates, checks, and changes data | ❌ No | `ProductManager.add_stock(code, quantity)` |

### Mixed (Hard to Test and Reuse) ❌

```python
    def add_stock_menu(self):
        code = input("Product Code: ")
        quantity = int(input("Quantity: "))
        product = self.data.inventory.get(code)
        if quantity <= 0:
            print("Error!")
        else:
            product.stock += quantity
            print("Done")
```

### Separate (Easy to Test and Reuse) ✅

```python
class ProductManager:
    ...

    def add_stock(self, code: str, quantity: int) -> int:
        """Logic: check and change data. No input, no print."""
        product = self.get_product(code)
        Validator.check_order_quantity(quantity)
        return product.add_stock(quantity)

    def add_stock_menu(self) -> None:
        """Menu: ask the user, call the logic, show the result."""
        try:
            code = input("Product Code: ")
            quantity = Validator.get_positive_integer("Quantity Received: ")
            new_stock = self.add_stock(code, quantity)
            print("New Stock:", new_stock)
        except ValueError as error:
            print("Error:", error)
```

### Why Separate?

| Reason | Explanation |
|---|---|
| **Testing** | A test can call `app.products.add_stock("PR102", 5)` directly. It cannot type into `input()`. |
| **Reuse** | On **Day 23**, our **Flask** website will call the **same** `add_stock()`, with a web form instead of `input()`. |
| **Easy to read** | Each method does **one** job. |

### The New `OrderSummary` Class Follows the Same Rule

| Method | Kind |
|---|---|
| `build_summary_text(order)` | **Logic**: returns the summary as text |
| `save_order_summary(order)` | **Logic**: writes the file, returns its path |
| `save_summary_menu()` | **Menu**: asks for the order ID, calls the logic, prints the result |

> **Rule:** `input()` and `print()` belong **only** in menu methods.

---

## 4. Improve Unclear Names and Remove Repeated Code

### Unclear Names

Code is read **many more times** than it is written. A good name **explains itself**.

| Unclear ❌ | Clear ✅ | Why |
|---|---|---|
| `d` | `draft_order` | Says what it holds |
| `x` | `quantity` | Says what it means |
| `calc()` | `calculate_order_total()` | Says what it does |
| `Validator.check_quantity()` | `Validator.check_stock()` | We have **two** checks; the name should say this one checks **stock** |

> In our `Validator` class, `check_quantity()` (is there enough **stock**?) and `check_order_quantity()` (is the quantity **positive**?) sound almost the same.
> Renaming `check_quantity()` to **`check_stock()`** removes the confusion.

```python
class Validator:
    ...

    @staticmethod
    def check_stock(product: "Product", quantity: int) -> None:     # renamed
        ...
```

> After renaming, update **every place** that uses it: `OrderManager.place_order()` and the tests.

### Repeated Code (1): Finding a Product

If the **same code** appears in **many places**, a bug must be fixed **many times**. ❌

**Before:** this appears in `place_order`, `update_product`, `delete_product`, `add_stock`, and `add_item_to_draft`:

```python
product = self.products.find_product(code)

if product is None:
    raise KeyError("Product not found.")
```

**After:** write it **once**, as a method of `ProductManager`:

```python
class ProductManager:
    ...

    def get_product(self, code: str) -> Product:
        """Return the product for a code. Raise ValueError if it is not found."""
        product = self.find_product(code)

        if product is None:
            raise ValueError("Product not found.")

        return product
```

Now each place uses **one line**:

```python
product = self.products.get_product(code)
```

> Bonus: the error message now shows as `Product not found.` instead of `'Product not found.'`.
> Python always shows a `KeyError` message **inside quotes**; a `ValueError` message has no quotes.

### Repeated Code (2): Showing a Product or an Item as Text

The same `print(f"... | {product.name} | Rs {product.price} ...")` code was written in **two** menu methods.
The same item line (`2 x Mouse @ Rs 500.00 = Rs 1000.00`) was written in **two** draft menus, and the summary needs it **again**.

**After:** each class gets a **method** that returns its line of text:

```python
class Product:
    ...

    def format_line(self) -> str:
        return f"{self.code} | {self.name} | Rs {self.price} | Stock: {self.stock} | {self.category}"


class OrderItem:
    ...

    def format_line(self) -> str:
        return f"{self.quantity} x {self.name} @ Rs {self.unit_price} = Rs {self.line_total()}"
```

```python
print(product.format_line())     # PR102 | Mouse | Rs 500 | Stock: 50 | Accessories
print(item.format_line())        # 2 x Mouse @ Rs 500.00 = Rs 1000.00
```

> The **object** knows how to describe **itself**. That's the idea of classes: data **and** actions together.

> This rule is called **DRY: Don't Repeat Yourself**.

### Refactoring

Improving the code **without changing what it does** is called **refactoring**.

> **How do we know nothing broke?** We run our **tests** from Day 14! ✅
> ```bash
> pytest -v
> ```

---

## 5. Review Changes with `git status` and `git diff`

Before every commit, **check what you changed**.

### `git status`: Which Files Changed?

```bash
git status
```

```
On branch main
Changes not staged for commit:
        modified:   draft_orders.py
        modified:   main.py
        modified:   order_item.py
        modified:   orders.py
        modified:   products.py
        modified:   validation.py

Untracked files:
        summaries.py
        tests/test_summaries.py
```

| Word | Meaning |
|---|---|
| **modified** | An existing file was changed |
| **Untracked** | A **new** file that Git is not tracking yet |
| **Changes to be committed** | Files added with `git add`, ready to commit |

### `git diff`: What Exactly Changed?

```bash
git diff
```

```diff
     @staticmethod
-    def check_quantity(
+    def check_stock(
         product: "Product",
         quantity: int
     ) -> None:
```

| Symbol | Meaning |
|---|---|
| `-` (red) | Line **removed** |
| `+` (green) | Line **added** |

| Command | Shows |
|---|---|
| `git status` | **Which** files changed |
| `git diff` | **What** changed (not yet added) |
| `git diff --staged` | What changed in files **already added** with `git add` |
| `git log --oneline` | A short list of past commits |

> Press **`q`** to exit a long `git diff` or `git log`.

---

## 6. Propose a Change with a Branch and a Pull Request

### What Is a Branch?

A **branch** is a **separate copy of your code** where you can try a change **without touching** the main code.

```
 main:      ●────●────●─────────────────●   (merged)
                       \               /
 branch:                ●────●────────●
                     (try a small improvement)
```

> **Think of a branch like a rough notebook:** try your idea there. If it works, copy it into the final notebook (`main`).

### What Is a Pull Request?

A **pull request (PR)** is a **request on GitHub** to **merge** a branch into `main`.
Others can **review** the change, **comment**, and **approve** it before it is merged.

### Step by Step

Our example improvement: show **(Low stock)**, **(In stock)**, or **(Out of stock)** in the product list, with a new `Product.stock_status()` method.
The full code for this change is in **`branch_demo.md`**.

**1. Create a new branch and switch to it**
```bash
git switch -c show-stock-status
```

**2. Make the change, check it, and commit**
```bash
git status
git diff
pytest -v
git add .
git commit -m "Show stock status in the product list"
```

**3. Push the branch to GitHub**
```bash
git push -u origin show-stock-status
```

**4. Open a pull request on GitHub**
- Open your repository on GitHub.
- Click **"Compare & pull request"**.
- Write a short **title** and **description** of the change.
- Click **"Create pull request"**.

**5. Review and merge**
- Check the **"Files changed"** tab.
- Click **"Merge pull request"** → **"Confirm merge"**.

**6. Update your local `main`**
```bash
git switch main
git pull
```

| Command | What it does |
|---|---|
| `git branch` | List branches (`*` shows the current one) |
| `git switch -c <name>` | **Create** a new branch and switch to it |
| `git switch <name>` | Switch to an existing branch |
| `git push -u origin <name>` | Upload a branch to GitHub |
| `git pull` | Download the latest changes |

> Branch names use **lowercase words joined with `-`**, and describe the change: `show-stock-status`, `fix-total-bug`.

---

## 7. Important Terms

| Term | Simple Meaning |
|---|---|
| **Workflow** | The steps from start to finish: load → prepare → save |
| **Order summary** | A readable text file about one order |
| **Menu method** | A method that talks to the user with `input()` and `print()` |
| **Logic method** | A method that calculates, checks, or changes data; no `input()` or `print()` |
| **`OrderSummary`** | Our new class that builds and saves order summary files |
| **`get_product()`** | `ProductManager` method: find a product or raise `ValueError` |
| **`format_line()`** | `Product` and `OrderItem` method: return the object as one line of text |
| **DRY** | Don't Repeat Yourself: write code once, reuse it |
| **Refactoring** | Improving code without changing what it does |
| **`git status`** | Shows which files changed |
| **`git diff`** | Shows exactly which lines changed |
| **Branch** | A separate copy of the code to try a change safely |
| **`main`** | The main branch, with the working code |
| **Pull request (PR)** | A request on GitHub to review and merge a branch into `main` |
| **Merge** | Combine a branch's changes into another branch |

---

## Today's Hands-On

1. Run the **complete workflow**:
   - **Load** products (start the program)
   - **Prepare** a draft order with several products
   - **Save** its **summary** file
2. **Clean up** the code:
   - Rename `Validator.check_quantity()` to **`Validator.check_stock()`**
   - Replace repeated "find or error" code with **`ProductManager.get_product()`**
   - Replace repeated print code with **`Product.format_line()`** and **`OrderItem.format_line()`**
   - Add the **`OrderSummary`** class and menu option **16. Save Order Summary**
   - Run **`pytest -v`** to check nothing broke
3. Review changes with **`git status`** and **`git diff`**.
4. Make **one small improvement** on a **branch**, and merge it with a **pull request**.

## Today's Git Task

Commit and push:
- ✅ The working Python application
- ✅ The updated instructions (README)

```bash
git status
git diff
git add .
git commit -m "Finish the Python version: clean code and order summaries"
git push
```

---

## Day 15 Summary

- The **complete workflow**: **load** products → **prepare** an order → **save** its summary.
- Keep **menu methods** (`input`, `print`) **separate** from **logic methods** (calculations and checks).
- Use **clear names** and **don't repeat yourself**. Improving code safely is **refactoring**; tests prove nothing broke.
- **`git status`** shows **which** files changed; **`git diff`** shows **what** changed.
- A **branch** lets you try a change safely; a **pull request** proposes merging it into `main`.
