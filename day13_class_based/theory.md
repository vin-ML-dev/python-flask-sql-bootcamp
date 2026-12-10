# Day 13: Understand Classes and Objects

## Today's Topics

1. What are we building today?
2. What is a class? What is an object?
3. Create a class and objects
4. `__init__`: set starting values
5. Attributes: the data of an object
6. Methods: the actions of an object
7. Reuse existing functions inside a class
8. Important terms

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

Yesterday, each order item was a **dictionary**, and the line total was calculated in a **separate function**:

```python
item = {"code": "PR102", "name": "Mouse", "unit_price": "500.00", "quantity": 2}

line_total = to_money(item["unit_price"]) * item["quantity"]
```

The **data** (the item) and the **action** (calculating its total) live in **different places**.

Today, we will:
1. Create an **`OrderItem` class** that keeps the item's **data** and **actions together**.
2. Add a **method** that calculates the item's **total**.
3. **Compare** its result with the **earlier function**: both must give the same answer.
4. **Update the order code** to use the class.

---

## 2. What Is a Class? What Is an Object?

| | Meaning | Real-life example |
|---|---|---|
| **Class** | A **blueprint** (design) for making things | The **design** of an order slip |
| **Object** | One **real thing** made from the blueprint | **One filled-in** order slip |

> **Think of a cookie cutter:** the **cutter** is the **class**. Each **cookie** is an **object**.
> One cutter makes many cookies; each cookie can have different toppings.

```
          Class: OrderItem  (the blueprint)
                 │
     ┌───────────┼───────────┐
     ▼           ▼           ▼
  Object 1     Object 2     Object 3
  Mouse x 2    Keyboard x 1  USB Cable x 3
```

Each object has:
- **Attributes**: its **data** (code, name, price, quantity)
- **Methods**: its **actions** (calculate the total)

> You have already used objects! A string is an object: `"nb-001".upper()`. `upper()` is a **method** of the string.

---

## 3. Create a Class and Objects

### Create a Class

```python
class OrderItem:
    pass
```

- **`class`** creates a class.
- Class names use **CapitalWords** (no underscores): `OrderItem`, not `order_item`.
- `pass` means "nothing here yet".

### Create Objects

```python
item1 = OrderItem()
item2 = OrderItem()
```

> Calling the class name **with brackets** creates a **new object**.

---

## 4. `__init__`: Set Starting Values

**`__init__`** is a special method that **runs automatically** when a new object is created.
We use it to give the object its **starting values**.

```python
class OrderItem:

    def __init__(self, code, name, unit_price, quantity):
        self.code = code
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity
```

```python
item = OrderItem("PR102", "Mouse", 500, 2)

print(item.name)        # Mouse
print(item.quantity)    # 2
```

### What Is `self`?

**`self`** means **"this object"**.

```
item = OrderItem("PR102", "Mouse", 500, 2)
                     │
                     ▼
     self.name = "Mouse"   means   item.name = "Mouse"
```

| Code | Meaning |
|---|---|
| `def __init__(self, ...)` | `self` is **always the first** parameter of a method |
| `self.name = name` | Save the value `name` **inside this object** |
| `OrderItem("PR102", "Mouse", 500, 2)` | We **don't** pass `self`. Python passes it automatically. |

> `__init__` has **two underscores** on each side, like `__name__`.

---

## 5. Attributes: The Data of an Object

**Attributes** are the **variables that belong to an object**.

```python
mouse = OrderItem("PR102", "Mouse", 500, 2)
cable = OrderItem("PR105", "USB Cable", 200, 3)

print(mouse.name, mouse.quantity)   # Mouse 2
print(cable.name, cable.quantity)   # USB Cable 3
```

> Each object has its **own** attributes. Changing one object does **not** change another.

### Read and Change an Attribute

```python
mouse.quantity = 4         # change
print(mouse.quantity)      # 4
print(cable.quantity)      # 3  (not changed)
```

| | Dictionary | Object |
|---|---|---|
| **Read** | `item["name"]` | `item.name` |
| **Change** | `item["quantity"] = 4` | `item.quantity = 4` |

---

## 6. Methods: The Actions of an Object

A **method** is a **function inside a class**. It can use the object's attributes through `self`.

```python
class OrderItem:

    def __init__(self, code, name, unit_price, quantity):
        self.code = code
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity

    def line_total(self):
        """Return unit price × quantity."""
        return self.unit_price * self.quantity
```

```python
mouse = OrderItem("PR102", "Mouse", 500, 2)
print(mouse.line_total())     # 1000
```

| | Function | Method |
|---|---|---|
| **Where** | Outside a class | Inside a class |
| **How to call** | `calculate_total(500, 2)` | `mouse.line_total()` |
| **Gets data from** | Its parameters | The object (`self`) |

> The method **already knows** the price and quantity, because they are **inside the object**. We don't pass them again.

---

## 7. Reuse Existing Functions Inside a Class

We already have good, tested functions. A class can **use them** instead of writing the same code again.

| Existing function | Where we reuse it |
|---|---|
| `to_money()` (Day 12) | Turn the price into an exact `Decimal` |
| `check_order_quantity()` (Day 12) | Reject `0` or negative quantities |

```python
from decimal import Decimal

from money import to_money
from validation import check_order_quantity


class OrderItem:
    """One product line in an order."""

    def __init__(self, code: str, name: str, unit_price, quantity: int):
        check_order_quantity(quantity)              # reuse: check the quantity

        self.code = code
        self.name = name
        self.unit_price = to_money(unit_price)      # reuse: exact Decimal price
        self.quantity = quantity

    def line_total(self) -> Decimal:
        """Return unit price × quantity."""
        return self.unit_price * self.quantity
```

Now a bad item **cannot even be created**:

```python
item = OrderItem("PR102", "Mouse", 500, 0)
# ValueError: Quantity must be a positive whole number.
```

### Compare with the Earlier Function

Both ways must give the **same answer**:

```python
# Earlier way (Day 12)
earlier_total = to_money(500) * 2

# New way (class)
item = OrderItem("PR102", "Mouse", 500, 2)
class_total = item.line_total()

print(earlier_total)                    # 1000.00
print(class_total)                      # 1000.00
print(earlier_total == class_total)     # True ✅
```

> When we change **how** code is written, the **result must stay the same**. Comparing with the old way proves it.

### Turning an Object into a Dictionary

JSON files cannot store objects. A method can turn the object **back into a dictionary** for saving:

```python
    def to_dict(self) -> dict:
        """Return the item as a dictionary, ready to save in JSON."""
        return {
            "code": self.code,
            "name": self.name,
            "unit_price": str(self.unit_price),
            "quantity": self.quantity,
            "line_total": str(self.line_total())
        }
```

---

## 8. Important Terms

| Term | Simple Meaning |
|---|---|
| **Class** | A blueprint for making objects |
| **Object** | One real thing made from a class |
| **`class`** | The keyword to create a class |
| **Attribute** | Data that belongs to an object, like `item.quantity` |
| **Method** | A function inside a class, like `item.line_total()` |
| **`__init__`** | A special method that sets starting values when an object is created |
| **`self`** | Means "this object"; always the first parameter of a method |
| **Create an object** | Call the class with brackets: `OrderItem(...)` |
| **Reuse** | Use an existing function instead of writing the same code again |
| **`to_dict()`** | Our method that turns an object into a dictionary for saving |

---

## Today's Hands-On

1. Create an **`OrderItem`** class with:
   - **Attributes**: code, name, unit price, quantity
   - A **method** `line_total()` that calculates the item's total
2. **Reuse** `to_money()` and `check_order_quantity()` inside the class.
3. **Compare** `line_total()` with the **earlier calculation**. Both must give the same answer.
4. **Update the order code** to use the class.

Example:
```
Earlier function: Rs 1000.00
OrderItem method: Rs 1000.00
Same result? True
```

## Today's Git Task

Commit and push:
- ✅ The class
- ✅ The updated order code

```bash
git add .
git commit -m "Add OrderItem class and use it in draft orders"
git push
```

---

## Day 13 Summary

- A **class** is a blueprint. An **object** is one real thing made from it.
- **`__init__`** sets an object's **starting values**; **`self`** means "this object".
- **Attributes** are an object's **data**; **methods** are its **actions**.
- A class can **reuse existing functions** like `to_money()` and `check_order_quantity()`.
- When rewriting code as a class, **compare** with the old way: the **result must be the same**.
