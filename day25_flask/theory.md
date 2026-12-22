# Day 25: Manage Orders through Flask, in the API and the Online Store

## Today's Topics

1. What are we building today?
2. The life of an order: Draft → Confirmed → Cancelled
3. The order routes
4. Receive stock
5. Create orders and add items: read prices from the server's catalog
6. Confirm an order: check everything first, then change
7. Cancel an order: give stock back only once
8. Repeated actions and the 409 Conflict status
9. GET requests only read data
10. Check the data after a failed or repeated action
11. Test the order workflow
12. Add orders to the online store
13. Important terms

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

On Day 24, the API and the online store could create and update **products**.
Today, they can run the **whole order workflow**:

```
 receive stock  →  create order  →  add items  →  confirm  →  (cancel)
```

Today, we will:
1. **Complete** the provided **order routes**: stock receipts, orders, items, confirm, and cancel.
2. Read item **prices from the server's catalog**, never from the client.
3. **Reuse** the stock checks we already built.
4. Make sure a **failed** or **repeated** action **never** changes stock wrongly.
5. Use **Postman** to receive stock, confirm an order, and cancel it, and **check the data** after each step.
6. Add **order pages** to the **online store**, using the same methods.

---

## 2. The Life of an Order: Draft → Confirmed → Cancelled

Every order has a **status**. The status can only change in these ways:

```
            confirm                  cancel
  Draft  ────────────►  Confirmed  ────────────►  Cancelled
    │                                                ▲
    └────────────────────── cancel ──────────────────┘
```

| Status | Meaning | Stock |
|---|---|---|
| **Draft** | Being prepared; items can be added | **Not** reduced yet |
| **Confirmed** | Final; the customer will get the goods | **Reduced** |
| **Cancelled** | Stopped | Given **back** (if it was confirmed) |

| Action | Allowed when status is | Not allowed when status is |
|---|---|---|
| **Add item** | Draft | Confirmed, Cancelled |
| **Confirm** | Draft | Confirmed, Cancelled |
| **Cancel** | Draft, Confirmed | Cancelled |

> **Think of a train ticket:** you can **book** it once, and **cancel** it once. Cancelling twice must not give you your money back **twice**.

> These are the same **draft orders** from Day 12 (IDs like **D1001**). Today they can also be **confirmed** and **cancelled**.

---

## 3. The Order Routes

| Method and address | What it does | Success |
|---|---|---|
| `POST /stock-receipts` | Receive stock for a product | 200 |
| `POST /orders` | Create a new, empty draft order | 201 |
| `GET /orders` | List orders | 200 |
| `GET /orders/<order_id>` | View one order | 200 |
| `POST /orders/<order_id>/items` | Add an item to a draft order | 201 |
| `POST /orders/<order_id>/confirm` | Confirm: **reduce** stock | 200 |
| `POST /orders/<order_id>/cancel` | Cancel: give stock **back** | 200 |

### Items Belong to an Order

`/orders/D1001/items` means: **the items of order D1001**.

```
/orders/D1001/items
└──┬──┘ └─┬─┘ └─┬─┘
 orders  which   its
         order   items
```

### Actions: `/confirm` and `/cancel`

Confirming and cancelling are **actions** that **change** data, so they use **POST**:

```
POST /orders/D1001/confirm
POST /orders/D1001/cancel
```

> No body is needed. The **address** says which order and which action.

These routes are added to **PART 2** (the JSON API) of **`web_app.py`**. They use the same **`app`** and the same **`store`**.

---

## 4. Receive Stock

When goods **arrive** from a supplier, the store **receives stock**:

```
POST /stock-receipts
{"code": "PR101", "quantity": 5}
```

```python
@app.post("/stock-receipts")
def receive_stock():
    try:
        data = get_json_body()
        check_allowed_fields(data, ["code", "quantity"])
        check_required_fields(data, ["code", "quantity"])
        check_text(data, "code")
        check_whole_number(data, "quantity")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    product = store.products.find_product(data["code"])

    if product is None:
        return jsonify({"error": "Product not found."}), 404

    # add_stock() checks the quantity is more than 0.
    try:
        store.products.add_stock(product.code, data["quantity"])
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    store.storage.save_data()

    return jsonify({"received": data["quantity"], "product": product_to_json(product)})
```

> **Remember Day 24:** `PATCH /products` does **not** allow `stock`. Stock changes **only** when it is **received** (here) or **sold** (confirmed orders).

> We **reuse** the Day 24 JSON checks and the Day 15 `add_stock()` method. No rule is written twice.

---

## 5. Create Orders and Add Items

### Create an Order

```
POST /orders
```

**Response (201):**
```json
{"created_at": "2026-12-14 10:30:45", "items": [], "order_id": "D1001", "status": "Draft", "total": "0.00"}
```

> The response is made by `DraftOrder.to_dict()`, from our classes.

### Add an Item

```
POST /orders/D1001/items
{"code": "PR102", "quantity": 2}
```

**Response (201):**
```json
{
  "item": {"code": "PR102", "line_total": "1000.00", "name": "Mouse", "quantity": 2, "unit_price": "500.00"},
  "order": { ... the whole order ... }
}
```

### ⚠️ Never Trust a Price Sent by the Client

What if a client sends this?

```json
{"code": "PR101", "quantity": 1, "price": 1}
```

If we used that price, a **Laptop** would cost **Rs 1**. ❌

**The rule:** the client says **what** and **how many**. The **server** decides the **price**, from **its own catalog**.

| Field | Who decides |
|---|---|
| `code` (which product) | The client |
| `quantity` (how many) | The client |
| **Price** | **The server**, from the catalog |

So **`price` is not an allowed field**:

```python
check_allowed_fields(data, ["code", "quantity"])      # "price" → 400 Field not allowed: price
```

Then we **reuse** `add_item_to_draft()` (Days 13-15). It creates an `OrderItem` with the **catalog price**:

```python
item = store.drafts.add_item_to_draft(order, data["code"], data["quantity"])
```

> The price is **copied** into the order when the item is added (Day 12), so later catalog changes do not change it.

> Adding items does **not** change stock. Stock is checked and reduced only when the order is **confirmed**.

---

## 6. Confirm an Order: Check Everything First, Then Change

Confirming **reduces the stock** of **every** product in the order.

### The Danger: Changing Half the Stock

Order D1002 has **2 Mouse** (enough stock) and **99 Laptop** (only 15 in stock).

What if we reduce stock **one product at a time**?

```
 1. Mouse:  50 → 48   ✅ reduced
 2. Laptop: not enough → ❌ error

 Result: the order failed, but the Mouse stock was ALREADY reduced!  ❌
```

### The Solution: All or Nothing

**Check ALL products first. Change stock only if ALL checks pass.**

```python
class DraftOrderManager:
    ...

    def confirm_order(self, order: DraftOrder) -> None:
        if order.status != "Draft":
            raise ValueError("Only draft orders can be confirmed.")

        if not order.items:
            raise ValueError("Cannot confirm an order with no items.")

        needed = self.needed_stock(order)

        # STEP 1: Check ALL products first.
        for code, quantity in needed.items():
            product = self.products.get_product(code)
            try:
                Validator.check_stock(product, quantity)        # reuse Day 15
            except ValueError as error:
                raise ValueError(f"{code}: {error}")

        # STEP 2: Only now, change the stock of ALL products.
        for code, quantity in needed.items():
            self.products.get_product(code).remove_stock(quantity)

        # STEP 3: Change the status.
        order.status = "Confirmed"
```

```
 STEP 1 (check):   Mouse ✅   Laptop ❌  → stop with an error. Nothing changed. ✅
```

> This **"all or nothing"** idea is called a **transaction**. When we learn **SQL**, the database will do this for us.

> It is the same rule as **Day 8**: **check first, change later**, now for **many products** at once.

### The Same Product Twice

A customer may add **Mouse x 2**, then **Mouse x 3** again. We must check **5** Mouse, not 2 and 3 separately.

```python
def needed_stock(self, order: DraftOrder) -> dict:
    """Return {product code: total quantity} for all items."""
    needed = {}

    for item in order.items:
        needed[item.code] = needed.get(item.code, 0) + item.quantity

    return needed
```

| Items | `needed` |
|---|---|
| Mouse x 2, Laptop x 1, Mouse x 3 | `{"PR102": 5, "PR101": 1}` |

### The Route

```python
@app.post("/orders/<order_id>/confirm")
def confirm_order(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return jsonify({"error": "Order not found."}), 404

    # Repeated action: an order can only be confirmed once.
    if order.status != "Draft":
        return jsonify({"error": "Only draft orders can be confirmed."}), 409

    # Check first, change later: if one product does not have enough stock,
    # NO stock is changed.
    try:
        store.drafts.confirm_order(order)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    store.storage.save_data()

    return jsonify(order.to_dict())
```

> `find_draft_order()` is a new, small method of `DraftOrderManager`: it returns the order, or **`None`** if it does not exist, just like `find_product()`.

### Every Order Route Has the Same Shape

| Step | Code | If it fails |
|---|---|---|
| 1. Find the order | `order = store.drafts.find_draft_order(order_id)` | **404** |
| 2. Check the status | `if order.status != "Draft":` | **409** |
| 3. Do the action | `store.drafts.confirm_order(order)` | **400** |
| 4. Save and answer | `store.storage.save_data()` then `jsonify(order.to_dict())` | (200 on success) |

---

## 7. Cancel an Order: Give Stock Back Only Once

```python
def cancel_order(self, order: DraftOrder) -> None:
    if order.status == "Cancelled":
        raise ValueError("Order is already cancelled.")

    if order.status == "Confirmed":
        needed = self.needed_stock(order)

        # STEP 1: Check ALL products still exist.
        for code in needed:
            self.products.get_product(code)

        # STEP 2: Give the stock back.
        for code, quantity in needed.items():
            self.products.get_product(code).add_stock(quantity)

    # STEP 3: Change the status.
    order.status = "Cancelled"
```

| Status before cancel | Stock | Status after |
|---|---|---|
| **Draft** | Nothing to give back (it was never reduced) | Cancelled |
| **Confirmed** | **Given back** | Cancelled |
| **Cancelled** | ❌ **Rejected**: nothing changes | Cancelled |

> Because a cancelled order **cannot be cancelled again**, stock is **never given back twice**.

---

## 8. Repeated Actions and the 409 Conflict Status

A **repeated action** is the **same request sent again**, for example:
- The user **double-clicks** the Confirm button.
- The network is slow, so the client **sends the request again**.

| Request | First time | Second time |
|---|---|---|
| `POST /orders/D1001/confirm` | ✅ 200: stock reduced | ❌ **409**: `Only draft orders can be confirmed.` |
| `POST /orders/D1001/cancel` | ✅ 200: stock given back | ❌ **409**: `Order is already cancelled.` |

> **409 Conflict** means: **"this action does not fit the record's current status"**.

| Code | Meaning in our order routes |
|---|---|
| **400** | The request has a **problem**: bad JSON, quantity 0, not enough stock, an empty order |
| **404** | The order or product **does not exist** |
| **409** | The order's **status** does not allow this action: already confirmed, already cancelled |

> **Always check the status before changing anything.** This protects the stock from repeated actions.

---

## 9. GET Requests Only Read Data

A **GET** request must **never change** data.

| ✅ Correct | ❌ Wrong |
|---|---|
| `POST /orders/D1001/confirm` | `GET /orders/D1001/confirm` |

**Why?**
- Browsers, and some tools, may send GET requests **automatically**, for example to **preview** a link.
- A GET that confirms an order could confirm it **without anyone meaning to**.

Our confirm and cancel routes accept **only POST**. A GET gets:

```
GET /orders/D1001/confirm  →  405 Method Not Allowed
```

| Method | Our order routes use it for |
|---|---|
| **GET** | **Reading** orders: `/orders`, `/orders/D1001` |
| **POST** | **Every change**: create, add item, confirm, cancel, receive stock |

---

## 10. Check the Data After a Failed or Repeated Action

A response saying **"error"** is not enough. We also **check the data** to make sure **nothing changed wrongly**.

### In Postman

After each step, send:

```
GET /products/PR101
GET /products/PR102
```

| Step | Laptop stock | Mouse stock |
|---|---|---|
| Start | 10 | 50 |
| Receive 5 Laptops | **15** | 50 |
| Confirm D1001 (1 Laptop, 2 Mouse) | **14** | **48** |
| Confirm D1001 **again** (409) | 14 | 48 ← unchanged ✅ |
| Cancel D1001 | **15** | **50** |
| Cancel D1001 **again** (409) | 15 | 50 ← unchanged ✅ |
| Confirm D1002 with 99 Laptops (400) | 15 | 50 ← unchanged, even the Mouse ✅ |

### In the Saved File

Open **`data/products.json`** after each step. The saved stock must match the API.

> The full list of requests, in order, is in **`api_requests.md`** (requests 32 to 49).

---

## 11. Test the Order Workflow

A small helper makes the tests easy to read:

```python
def stock_of(client, code: str) -> int:
    """Read the current stock of a product through the API."""
    return client.get(f"/products/{code}").get_json()["stock"]
```

### Test a Repeated Action

```python
def test_confirm_twice_reduces_stock_once(client, order_id):
    client.post(f"/orders/{order_id}/confirm")

    response = client.post(f"/orders/{order_id}/confirm")

    assert response.status_code == 409
    assert stock_of(client, "PR102") == 48          # reduced only once
```

### Test a Failed Action

```python
def test_failed_confirm_changes_no_stock(client):
    ...
    response = client.post(f"/orders/{order_id}/confirm")

    assert response.status_code == 400
    assert stock_of(client, "PR102") == 50          # the Mouse stock was NOT reduced
```

> `order_id` is a **fixture** that creates an order with **2 Mouse** and **1 Laptop**, and returns its ID.

> **Test the data, not only the status code.** A 409 is correct only if the stock is **also** unchanged.

---

## 12. Add Orders to the Online Store

The API can now manage orders. We add **pages** for the same actions, in **PART 1** of `web_app.py`.
The pages and the API call the **same methods**, so the rules are the same.

| Page | What the user does | Same action in the API | Both call |
|---|---|---|---|
| `/receive-stock` | Fills in the form | `POST /stock-receipts` | `add_stock()` |
| `/shop/PR102` | Clicks **Add to order** | `POST /orders` and `POST /orders/D1001/items` | `create_draft_order()`, `add_item_to_draft()` |
| `/order-list` | Looks at all orders | `GET /orders` | |
| `/order-list/D1001` | Looks at one order | `GET /orders/D1001` | `find_draft_order()` |
| **Confirm order** button | Clicks it | `POST /orders/D1001/confirm` | `confirm_order()` |
| **Cancel this order** link, then **Yes** | Answers "Are you sure?" | `POST /orders/D1001/cancel` | `cancel_order()` |

### The Add to Order Form

```html
<form method="post">
    <label for="quantity">Quantity</label>
    <input id="quantity" name="quantity" value="1">

    <label for="order_id">Order</label>
    <select id="order_id" name="order_id">
        {% for order in drafts | reverse %}
            <option value="{{ order.order_id }}">{{ order.order_id }}</option>
        {% endfor %}
        <option value="">New order</option>
    </select>

    <button class="button">Add to order</button>
</form>
```

| HTML | Meaning |
|---|---|
| `<select>` | A drop-down list |
| `<option value="D1001">` | One choice. The **`value`** is what the form sends |
| `drafts \| reverse` | Go through the list backwards, so the **newest** draft comes first |

> The page **shows** the price, but the form **does not send** it. The server reads it from the **catalog** (section 5).

In the route, a form value is text, so we convert it first:

```python
# Check the quantity first, so a wrong value does not leave an empty order.
quantity = read_quantity(request.form.get("quantity", ""))
order_id = request.form.get("order_id", "")

if order_id == "":
    order = store.drafts.create_draft_order()
else:
    order = store.drafts.get_draft_order(order_id)

store.drafts.add_item_to_draft(order, product.code, quantity)
store.storage.save_data()
```

### The Confirm Button

A **link** sends **GET**, and GET must only **read** (section 9). So the button is a small **form** that sends **POST**:

```html
{% if order.status == "Draft" %}
    <form method="post" action="{{ url_for('confirm_order_page', order_id=order.order_id) }}">
        <button class="button">Confirm order</button>
    </form>
{% endif %}
```

| Part | Meaning |
|---|---|
| `{% if order.status == "Draft" %}` | Show the button only when this action is **allowed** |
| `action="..."` | The address that receives the form |

### Why Can a Confirmed Order Be Cancelled?

**Confirmed** means the products are **kept for this customer**. The customer can still **change their mind**, like in any online store. Then the products must go **back into stock**.

Cancelling is **rare**, and it **cannot be undone**, so the page does not push the user to do it:

| Status | Message | Main button | Small link |
|---|---|---|---|
| **Draft** | | **Confirm order** | Cancel this order |
| **Confirmed** | "Order confirmed." | **Continue shopping** | Cancel this order |
| **Cancelled** | "This order was cancelled." | **Continue shopping** | |

The link opens a page that asks **"Are you sure?"**. One route does both parts:

| Request | What happens |
|---|---|
| **GET** `/order-list/D1001/cancel` | Shows the question. **Nothing changes** |
| **POST** `/order-list/D1001/cancel` | The user clicked **Yes**: cancel, and give the stock back |

### The Confirm Route

```python
@app.post("/order-list/<order_id>/confirm")
def confirm_order_page(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return render_template("order_not_found.html", order_id=order_id), 404

    try:
        store.drafts.confirm_order(order)
    except ValueError as problem:
        return render_template("order.html", order=order, error=str(problem))

    store.storage.save_data()

    return redirect(url_for("order_page", order_id=order.order_id))
```

| Result | API | Page |
|---|---|---|
| Success | JSON and **200** | **Redirect** to the order page |
| Not enough stock | JSON and **400** | The order page with a **red message** |
| Order does not exist | JSON and **404** | The "Order not found" page (**404**) |

> **Hiding a button is not protection.** Someone can still send the request, for example with an old browser tab.
> The **method** checks the status again, so a repeated action never changes the stock twice.

---

## 13. Important Terms

| Term | Simple Meaning |
|---|---|
| **Order status** | Where the order is in its life: Draft, Confirmed, or Cancelled |
| **Stock receipt** | Recording goods that arrived at the store |
| **Order item** | One product line in an order |
| **Catalog price** | The price saved on the server, in the product catalog |
| **Confirm** | Make the order final and reduce the stock |
| **Cancel** | Stop the order and give the stock back if it was confirmed |
| **All or nothing** | Either every change happens, or none of them do |
| **Transaction** | A group of changes done "all or nothing" |
| **Repeated action** | The same request sent again (double-click, retry) |
| **409 Conflict** | The record's status does not allow this action |
| **`needed_stock()`** | Adds up the quantity of each product in an order |
| **`find_draft_order()`** | Returns the order, or `None` if it does not exist |
| **`<select>`** | A drop-down list in a form |
| **`action`** | The address that a form sends its data to |

---

## Today's Hands-On

1. Add the **logic methods** to `DraftOrderManager`: `find_draft_order()`, `needed_stock()`, `confirm_order()`, `cancel_order()`.
2. Add the **order routes** to `web_app.py`:
   - `POST /stock-receipts`
   - `POST /orders`, `GET /orders`, `GET /orders/<order_id>`
   - `POST /orders/<order_id>/items` (no `price` from the client)
   - `POST /orders/<order_id>/confirm` and `POST /orders/<order_id>/cancel`
3. In **Postman** (see `api_requests.md`):
   - **Receive** stock
   - **Create** an order, **add** items, and **confirm** it
   - **Cancel** it
   - Try a **failed** confirm and **repeated** confirm and cancel
   - **Check the stock** after every step
4. Add the **order pages** to the online store. Then, in the browser:
   - **Receive** 5 Laptops
   - Add **2 Mouse** and **1 Laptop** to one order
   - **Confirm** it, and look at the stock in the shop
   - **Cancel** it (answer **Yes**), and look at the stock again
   - Order **99 Laptops**, and read the error
5. Add **workflow tests** in `tests/test_api_orders.py` and `tests/test_order_pages.py`.

## Today's Git Task

Commit and push:
- ✅ The order routes (`web_app.py`)
- ✅ The confirm and cancel logic (`draft_orders.py`)
- ✅ The order pages (`templates/`, `static/style.css`, `form_checks.py`)
- ✅ The workflow tests (`tests/test_api_orders.py`, `tests/test_order_pages.py`)

```bash
git add .
git commit -m "Add orders to the API and the online store"
git push
```

---

## Day 25 Summary

- An order moves **Draft → Confirmed → Cancelled**. Each action is allowed only from the right **status**.
- **Prices come from the server's catalog.** The client sends only the product **code** and **quantity**.
- **Confirm** checks **all** products first, then reduces stock: **all or nothing**.
- **Cancel** gives stock back **only if** the order was confirmed, and **only once**.
- A **repeated action** returns **409 Conflict** and **changes nothing**.
- **GET only reads.** Every change uses **POST**.
- After a failed or repeated action, **check the data**, not only the status code.
- The **store pages** and the **API** call the **same methods**, so they follow the same rules.
- **Confirm** and **Yes, cancel** are buttons in a **POST form**. Before cancelling, the page asks **"Are you sure?"**.
