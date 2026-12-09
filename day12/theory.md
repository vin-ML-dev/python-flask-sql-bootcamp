# Day 12: Create Orders with Dates and Totals

## Today's Topics

1. What are we building today?
2. Work with dates and times using `datetime`
3. Calculate money accurately with `Decimal`
4. Check that order quantities are positive whole numbers
5. Draft orders: orders that are not yet confirmed
6. Save each item's price when it is added to the order
7. Important terms

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

Right now, one order can have only **one product**. But real customers buy **many products** at once:

```
Customer buys:  2 Mouse  +  1 Keyboard  +  3 USB Cable
```

Today, we will:
1. Create a **draft order** with **several products**.
2. Save the **date and time** the order was created.
3. Calculate the **total** accurately using **`Decimal`**.
4. Make sure **changing a catalog price does not change prices already in the order**.

---

## 2. Work with Dates and Times Using `datetime`

Python has a built-in **`datetime`** module.

### Today's Date and the Current Time

```python
from datetime import date, datetime

print(date.today())       # 2026-12-06
print(datetime.now())     # 2026-12-06 10:30:45.123456
```

| Code | Gives | Example |
|---|---|---|
| `date.today()` | Only the **date** | `2026-12-06` |
| `datetime.now()` | **Date and time** | `2026-12-06 10:30:45.123456` |

### Format a Date for People: `strftime`

**`strftime`** ("string format time") turns a date into **readable text**.

```python
now = datetime.now()

print(now.strftime("%d-%m-%Y"))          # 06-12-2026
print(now.strftime("%d-%m-%Y %I:%M %p")) # 06-12-2026 10:30 AM
print(now.strftime("%Y-%m-%d %H:%M:%S")) # 2026-12-06 10:30:45
```

| Code | Meaning | Example |
|---|---|---|
| `%d` | Day | `06` |
| `%m` | Month (number) | `12` |
| `%Y` | Year | `2026` |
| `%H` | Hour (24-hour clock) | `10` |
| `%I` | Hour (12-hour clock) | `10` |
| `%M` | Minutes | `30` |
| `%S` | Seconds | `45` |
| `%p` | AM or PM | `AM` |

> **To save** in a file, use `"%Y-%m-%d %H:%M:%S"` (year first). Dates in this format **sort correctly** as text.

---

## 3. Calculate Money Accurately with `Decimal`

Decimal is a data type used to represent decimal numbers with high precision.
Decimal numbers with high precision means storing and calculating decimal values exactly.

### The Problem with Decimal Numbers (`float`)

Computers store `float` numbers in a way that is **not always exact**:

```python
print(0.1 + 0.2)       # 0.30000000000000004  ❌
print(1.10 * 3)        # 3.3000000000000003   ❌
```

A tiny error, repeated over many orders, becomes a **wrong bill**.

### The Solution: `Decimal`

The built-in **`decimal`** module stores numbers **exactly**, like we write them on paper.

```python
from decimal import Decimal

print(Decimal("0.1") + Decimal("0.2"))   # 0.3   ✅
print(Decimal("1.10") * 3)               # 3.30  ✅
```

> ⚠️ Create a `Decimal` from **text** (in quotes): `Decimal("1.10")`.
> `Decimal(1.10)` copies the float **with its error**.

### The Provided Money Helper

We use a **helper function** that turns any entered price into an exact `Decimal` in **Rs**, rounded to **2 decimal places**:

```python
from decimal import Decimal, ROUND_HALF_UP


def to_money(value) -> Decimal:
    """Convert a price to an exact Decimal amount in Rs, with 2 decimal places."""
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
```

| Part | Meaning |
|---|---|
| `Decimal(str(value))` | Turn the value into **text** first, then into an exact `Decimal` |
| `.quantize(Decimal("0.01"))` | Keep exactly **2 decimal places** (paise) |
| `ROUND_HALF_UP` | Round like in school: `.005` and above goes **up** |

```python
print(to_money("499.99"))    # 499.99
print(to_money(500))         # 500.00
print(to_money("12.345"))    # 12.35   (rounded up)
```

### Use `Decimal` in Calculations

```python
price = to_money("499.99")
quantity = 3

line_total = price * quantity
print(line_total)            # 1499.97  ✅ exact
```

> `Decimal` × whole number (`int`) works perfectly.
> Don't mix `Decimal` with `float`: `Decimal("1.10") * 1.5` gives an **error**.

---

## 4. Check That Order Quantities Are Positive Whole Numbers

You cannot sell **half** a mouse, **zero** keyboards, or **−2** cables.

| Input | Valid? | Why |
|---|---|---|
| `3` | ✅ | Positive whole number |
| `0` | ❌ | Must be more than 0 |
| `-2` | ❌ | Cannot be negative |
| `2.5` | ❌ | Must be a whole number |
| `abc` | ❌ | Not a number |

```python
def check_order_quantity(quantity: int) -> None:
    """Raise ValueError if the quantity is not a positive whole number."""
    if quantity <= 0:
        raise ValueError("Quantity must be a positive whole number.")
```

> `int("2.5")` already raises a `ValueError`, so decimal quantities are rejected when we convert the input.

---

## 5. Draft Orders

A **draft order** is an order that is **not yet confirmed**.

> **Think of it like a shopping cart:** you can add products, and nothing is final until you check out.

| Status | Meaning |
|---|---|
| **Draft** | Products are being added. Stock is **not** reduced yet. |
| **Confirmed** | The order is final. (We confirm orders in a later class.) |

### What a Draft Order Looks Like

```python
order = {
    "order_id": 1001,
    "created_at": "2026-12-06 10:30:45",
    "status": "Draft",
    "items": [
        {"code": "PR102", "name": "Mouse", "unit_price": "500.00", "quantity": 2, "line_total": "1000.00"},
        {"code": "PR103", "name": "Keyboard", "unit_price": "1200.00", "quantity": 1, "line_total": "1200.00"},
    ],
    "total": "2200.00"
}
```

| Field | Meaning |
|---|---|
| `created_at` | Date and time the order was created |
| `status` | `"Draft"` until it is confirmed |
| `items` | A **list** of products in the order |
| `unit_price` | The price of **one** unit |
| `line_total` | `unit_price × quantity` for that product |
| `total` | The sum of all line totals |

> JSON cannot store `Decimal`, so money is saved as **text** like `"500.00"`. We turn it back into `Decimal` with `to_money()` when we calculate.

### Calculate the Order Total

```python
total = to_money(0)

for item in order["items"]:
    total = total + to_money(item["line_total"])

print("Total: Rs", total)      # Total: Rs 2200.00
```

---

## 6. Save Each Item's Price When It Is Added

### The Problem

A customer adds **Mouse at Rs 500** to their order.
Then the store **raises the price** of Mouse to **Rs 550**.

Should the customer's order change to Rs 550? **No!** ❌
The customer agreed to **Rs 500** when they added it.

### The Solution: Copy the Price into the Order

When a product is added, **copy its price** into the order item.

```python
product = inventory["PR102"]       # Mouse, price 500

item = {
    "code": "PR102",
    "name": product["name"],
    "unit_price": str(to_money(product["price"])),   # copy the price NOW
    "quantity": 2
}
```

Now, if the catalog price changes:

```python
inventory["PR102"]["price"] = 550     # catalog price changes

print(inventory["PR102"]["price"])    # 550       (new price in the catalog)
print(item["unit_price"])             # 500.00    (order keeps the old price) ✅
```

```
 Catalog:   Mouse ── price ──► 550    (can change any time)
 Order:     Mouse ── unit_price ──► 500.00   (saved when added, never changes)
```

| | Catalog price | Price in the order |
|---|---|---|
| **Where** | `inventory` | Each order item |
| **Can change?** | ✅ Yes, any time | ❌ No, saved when the item was added |
| **Used for** | New orders | This order's bill |

> **Rule:** an order **remembers** the price at the moment each product was added.

---

## 7. Important Terms

| Term | Simple Meaning |
|---|---|
| **`datetime`** | A built-in module for dates and times |
| **`date.today()`** | Today's date |
| **`datetime.now()`** | The current date and time |
| **`strftime`** | Turns a date into readable text, like `06-12-2026` |
| **`float`** | A decimal number that is not always exact |
| **`Decimal`** | A number type that stores money exactly |
| **`to_money()`** | Our helper: converts a price to an exact `Decimal` with 2 decimal places |
| **`quantize`** | Rounds a `Decimal` to a fixed number of decimal places |
| **Draft order** | An order that is not yet confirmed (like a shopping cart) |
| **Order item** | One product line in an order: product, unit price, quantity |
| **Unit price** | The price of one unit |
| **Line total** | Unit price × quantity for one item |
| **Order total** | The sum of all line totals |
| **Saved price** | The price copied into the order when the item was added |

---

## Today's Hands-On

1. Create a **draft order** with the **date and time**.
2. **Add several products**, checking that each quantity is a **positive whole number**.
3. Calculate the **order total** using `Decimal`.
4. **Change a catalog price** and check that the price **in the order does not change**.

Example:
```
Draft order 1001 created on 06-12-2026 10:30 AM

Product Code: PR102
Quantity: 2
Added: 2 x Mouse @ Rs 500.00 = Rs 1000.00

Product Code: PR105
Quantity: 3
Added: 3 x USB Cable @ Rs 200.00 = Rs 600.00

Order Total: Rs 1600.00
```

## Today's Git Task

Commit and push:
- ✅ The draft-order code
- ✅ The calculation checks

```bash
git add .
git commit -m "Add draft orders with dates and Decimal totals"
git push
```

---

## Day 12 Summary

- **`datetime`** gives the date and time; **`strftime`** formats it for people.
- **`float`** is not exact for money. **`Decimal`** is.
- The **`to_money()`** helper converts any price into an exact `Decimal` in Rs with 2 decimal places.
- Order quantities must be **positive whole numbers**.
- A **draft order** is not yet confirmed. It has a **list of items** and a **total**.
- **Copy each item's price** into the order, so later catalog price changes **don't change** the order.
