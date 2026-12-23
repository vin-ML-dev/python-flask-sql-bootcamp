# Day 28: Show Reports and Download Results

## Today's Topics

1. What are we building today?
2. The three reports
3. Save the stock history
4. The report logic: rows and totals
5. Filters with starting values
6. Wrong filters and empty reports
7. The report route and page
8. Download a CSV file
9. Keep the data files private
10. Compare the totals
11. Test the reports
12. Important terms

---

## How to Run Today's Code

> **The file to run is `web_app.py`.**

**Step 1: Open the `code` folder** in VS Code, and open a terminal there.

**Step 2: Create and activate a virtual environment** (create it only the first time)

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac/Linux
```

**Step 3: Install the packages** (nothing new today, the same as Day 27)

```bash
pip install -r requirements.txt
```

**Step 4: Start the web app**

```bash
python web_app.py
```

```
 * Running on http://127.0.0.1:5000
```

**Step 5: Open the reports**

1. Open http://127.0.0.1:5000 and click **Log in**. The first time, you create an account (Day 27).
2. Click **Reports** in the menu.

| Address | Report |
|---|---|
| http://127.0.0.1:5000/sales-report | Sales |
| http://127.0.0.1:5000/low-stock | Low stock |
| http://127.0.0.1:5000/stock-history | Stock history |

**To stop the app:** press **Ctrl + C** in the terminal.

### Which File Does What?

| File | Run it? | What it does |
|---|---|---|
| **`web_app.py`** | ✅ **Yes** | Starts the Flask web app |
| `main.py` | Only for the old menu | The terminal menu from Day 15. Do not run it together with `web_app.py` |
| **`report_checks.py`** | ✅ Yes, to check the totals | Compares the reports with the saved files: `python report_checks.py` |
| The other `.py` files | ❌ No | `web_app.py` imports them |

**To run the tests:** `pytest -v` → **139 passed**

### If Something Goes Wrong

| Message | What to do |
|---|---|
| `No module named 'flask'` (or another package) | Activate `.venv`, then do Step 3 again |
| `can't open file 'web_app.py'` | You are in the wrong folder. Go to the `code` folder: `cd code` |
| `Address already in use` | The app is already running in another terminal. Stop it with **Ctrl + C** |
| `Wrong username or password`, and you forgot it | Stop the app, delete `data/users.json`, start the app, and create an account again. This deletes **all** accounts |
| The sales report says `No sales for these filters.` | It starts from the **first day of this month**. The sample sale is on **2026-12-10**. Choose an earlier **From date** |
| The page looks old after a CSS change | Press **Ctrl + F5** |

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

The store owner asks:
- How much did we **sell** this month?
- Which products do we need to **buy** again?
- **Why** is the Mouse stock 47 and not 50?

Today, we will:
1. Show three **reports** as web pages.
2. Add **filters**: dates and product.
3. **Download** each report as a **CSV** file.
4. **Check** that the totals are right.

> We have not learned SQL yet, so the reports read our **JSON data**. Later, a database will give us the same rows. The pages, filters, and downloads stay the same.

---

## 2. The Three Reports

| Report | Question | Filters |
|---|---|---|
| **Sales** | What did we sell, and for how much? | From date, To date, Product |
| **Low stock** | Which products are almost finished? | A limit, like 10 |
| **Stock history** | When and why did the stock change? | From date, To date, Product |

### What Counts as a Sale?

| Order status | In the sales report? |
|---|---|
| Draft | ❌ Not sold yet |
| **Confirmed** | ✅ Yes |
| Cancelled | ❌ The stock came back |

> Orders from the old menu (Day 15) are in the report too. If the customer **returned** some units, only the units they kept are counted.

> The report uses the **order date**: the day the order was made.

---

## 3. Save the Stock History

Until today, we only saved the stock **now**. We did not know **why** it changed. ❌

Now each change is one record in **`data/stock_history.json`**:

```json
{
    "created_at": "2026-12-10 09:00:00",
    "code": "PR105",
    "name": "USB Cable",
    "change": -1,
    "stock_after": 19,
    "reason": "Order 1001"
}
```

> **Think of a bank passbook:** it shows every amount that came in or went out, and the balance after it.

| What happens | Change | Reason |
|---|---|---|
| A new product | `+30` | `Opening stock` |
| Goods arrive | `+5` | `Stock received` |
| An order is confirmed | `-2` | `Order D1001` |
| A confirmed order is cancelled | `+2` | `Order D1001 cancelled` |

### Record It in the Classes

```python
product.add_stock(quantity)

# Day 28: remember the change.
self.data.record_stock_change(product, quantity, "Stock received")
```

> We wrote this in the **classes** (`products.py`, `orders.py`, `draft_orders.py`), not in the routes. So the pages, the API, and the old menu **all** save the history.

---

## 4. The Report Logic: `store_reports.py`

The class `StoreReports` makes the rows. It has no `input()`, no `print()`, and no HTML.

| Method | Returns |
|---|---|
| `sales(filters)` | The sales rows, newest first |
| `sales_totals(rows)` | Orders, units, and revenue |
| `low_stock(limit)` | The products with this stock or less, lowest first |
| `stock_history(filters)` | The stock changes, newest first |

Each row is a **dictionary**:

```python
{"date": "2026-12-24 10:30:00", "order_id": "D1001", "code": "PR103",
 "product": "Keyboard", "quantity": 2, "total": Decimal("2400.00")}
```

### Add Up the Totals

```python
# A set has no duplicates: an order with 2 products is counted once.
orders = set()
units = 0
revenue = Money.to_money(0)

for row in rows:
    orders.add(row["order_id"])
    units = units + row["quantity"]
    revenue = revenue + row["total"]
```

> The totals are made from the **same rows** that we show. So the page and its total always agree.

### Does a Row Match the Filters?

```python
# "2026-12-24 10:30:45" -> "2026-12-24"
day = row["date"][:10]

# Dates with the year first sort correctly as text (Day 12).
if day < filters["from_date"] or day > filters["to_date"]:
    return False

# An empty product means "all products".
return filters["product"] == "" or row["code"] == filters["product"]
```

> **Both** days are included. We remove the time first. If we forget this, sales on the **last day** are missing.

---

## 5. Filters with Starting Values

The filters are in the **address**, after the `?` (Day 24):

```
/sales-report?from_date=2026-12-01&to_date=2026-12-24&product=PR103
```

### The Form Uses GET

```html
<form method="get" class="report-filters">
    <input type="date" name="from_date" value="{{ filters.from_date }}">
    ...
</form>
```

| | `method="get"` | `method="post"` |
|---|---|---|
| Use it to | **Read** | **Change** something |
| The values go | In the address | Inside the request |
| CSRF token | Not needed: nothing changes | Needed |

> You can **bookmark** a report, because its filters are in the address.

### Starting Values

When the page opens for the first time, there are no filters in the address. So we choose clear **starting values**:

| Filter | Starting value |
|---|---|
| From date | The first day of **this month** |
| To date | **Today** |
| Product | All products |
| Low-stock limit | 10 |

```python
today = date.today()

return {
    "from_date": request.args.get("from_date") or today.replace(day=1).isoformat(),
    "to_date": request.args.get("to_date") or today.isoformat(),
    "product": request.args.get("product", "").strip().upper()
}
```

| Code | Meaning |
|---|---|
| `request.args.get("from_date")` | Read the filter from the address |
| `or ...` | If it is missing or empty, use this value |
| `today.replace(day=1)` | The first day of this month |
| `.isoformat()` | The date as text: `"2026-12-24"` |

> The starting values are **shown in the boxes**, so the user always knows what they are looking at.

---

## 6. Wrong Filters and Empty Reports

These are **two different** situations:

| Situation | Example | What we show | Status |
|---|---|---|---|
| **Wrong filter** | From date is after To date | A red **error** | **400** |
| **No results** | Nobody bought a Monitor | A normal **message** | **200** |

> An empty report is **not** an error. The answer is just "nothing".

### Check the Filters: `report_filters.py`

| Wrong filter | Message |
|---|---|
| `from_date=abc` | `From date must be a real date, like 2026-12-24.` |
| `to_date=2026-02-30` | `To date must be a real date, like 2026-12-24.` |
| From date is after To date | `From date cannot be after To date.` |
| `product=ZZ999` | `Product not found.` |
| `limit=abc` | `Limit must be a whole number.` |

```python
try:
    return date.fromisoformat(text).isoformat()
except ValueError:
    raise ValueError(f"{label} must be a real date, like 2026-12-24.")
```

> The browser shows a calendar, but a person can still type anything in the **address**. The **server** must check (Day 26).

---

## 7. The Report Route and Page

```python
@app.get("/sales-report")
def sales_report_page():
    filters = read_filters()
    products = store.data.inventory.values()

    try:
        check_filters(filters, store.data.inventory)
    except ValueError as problem:
        return render_template("sales_report.html", filters=filters, products=products, error=str(problem)), 400

    rows = store.store_reports.sales(filters)
    totals = store.store_reports.sales_totals(rows)

    return render_template("sales_report.html", filters=filters, products=products, rows=rows, totals=totals)
```

```
 Read the filters ──► check them ──► get the rows ──► show the page
                          │
                        wrong ──► show the error (400)
```

The page has three parts:

```html
{% if error %}
    <p class="error">{{ error }}</p>
{% elif not rows %}
    <p class="empty">No sales for these filters. Try other dates or another product.</p>
{% else %}
    ... the totals, the table, and the download button ...
{% endif %}
```

> The reports are **not** in `PUBLIC_ROUTES`. So `require_login()` from Day 27 protects them, and we write nothing new.

---

## 8. Download a CSV File

A **CSV** file opens in Excel or Google Sheets (Day 11).

```python
@app.get("/sales-report/download")
def sales_download_page():
    filters = read_filters()
    ...
    rows = store.store_reports.sales(filters)

    return csv_download(rows, ["date", "order_id", "code", "product", "quantity", "total"], "sales.csv")
```

> The download uses the **same filters** and the **same method** as the page. So the file has the same rows.

### Make the File in Memory: `csv_download.py`

```python
# StringIO works like an open file, but it is only in memory.
file = StringIO(newline="")

# The same DictWriter as on Day 11.
writer = csv.DictWriter(file, fieldnames=columns)
writer.writeheader()

for row in rows:
    writer.writerow({column: safe_text(row[column]) for column in columns})

return Response(
    file.getvalue().encode("utf-8-sig"),
    mimetype="text/csv",
    headers={"Content-Disposition": f"attachment; filename={filename}"}
)
```

| Code | Meaning |
|---|---|
| `StringIO()` | A "file" in memory. Nothing is saved on the disk |
| `mimetype="text/csv"` | Tells the browser: this is CSV |
| `Content-Disposition: attachment` | Tells the browser: **download** it, do not show it |
| `safe_text()` | A name like `=1+1` could run as a **formula** in Excel. This makes it plain text |

### Send the Filters to the Download

```html
<a class="button" href="{{ url_for('sales_download_page', **filters) }}">Download CSV</a>
```

> `**filters` puts every filter from the dictionary into the address.

---

## 9. Keep the Data Files Private

Our `data` folder has **password hashes** and **phone numbers**. A person must never download it.

| | What we do |
|---|---|
| ✅ Good | **Make** a new CSV with only the columns of the report |
| ❌ Bad | Send a file from the `data` folder |
| ❌ Bad | Let the user choose a file name: `/download?file=users.json` |

> Flask only gives out files from the **`static`** folder. So never put data in `static`.

**Try it:** open http://127.0.0.1:5000/data/users.json. You see **Not found** (404). ✅

> Later, the same rule is for the database file: people get **reports**, never the **database**.

---

## 10. Compare the Totals

A report can look nice and still be **wrong**. So we add the numbers again in a **different way**:

```bash
python report_checks.py
```

```
========== 1. SALES ==========
Files: Rs 200.00
Report: Rs 200.00
Same result? True

========== 2. STOCK ==========
All the changes of a product, added together, must be its stock now.

Laptop: history 10, stock 10, same? True
Mouse: history 50, stock 50, same? True
...
```

| Check | Compare |
|---|---|
| Sales | The report **and** the numbers in the saved order files |
| Stock | All the changes added together **and** the stock now |

> Later, we will compare the totals with **SQL** results in the same way.

---

## 11. Test the Reports

```python
def test_sales_product_filter(sales):
    page = sales.get("/sales-report?from_date=2026-11-01&to_date=2026-11-30&product=PR102").text

    assert "<strong>3</strong> units sold" in page
    assert "Rs 1500.00" in page
```

> We know the answer **before** the test: 3 mice × Rs 500 = **Rs 1500**.

| Situation | Expected |
|---|---|
| Draft and cancelled orders | Not in the sales |
| A sale on the first or last day | It is in the report |
| The CSV file | The same totals as the page |
| Every change of stock | One new line in the history |
| A confirm that **fails** | No new line in the history |
| Wrong filters | 400 and a clear message |
| A visitor opens a report or a download | Redirect to `/login` |
| `/data/users.json` | 404 |

---

## 12. Important Terms

| Term | Simple Meaning |
|---|---|
| **Report** | Data that answers one question |
| **Filter** | Show only some of the rows |
| **Starting value** | The filter value when the user has not chosen one |
| **Query parameter** | A value after the `?` in the address |
| **Stock history** | Every change of the stock, with the date and the reason |
| **`date.fromisoformat()`** | Turns text into a date. `ValueError` if it is not real |
| **Set** | A group of values with no duplicates |
| **`StringIO`** | A file in memory |
| **`Response`** | A Flask answer that we build ourselves |
| **`Content-Disposition`** | Tells the browser to download, and the file name |

---

## Today's Hands-On

1. Start the app, log in, and click **Reports**.
2. Make an order with **2 Keyboards**, and **confirm** it. Is it in the **Sales** report?
3. Open **Stock history**. Find your order.
4. **Cancel** the order. Check **Sales** and **Stock history** again. What changed?
5. Filter by **product** and by **dates**. Look at the address.
6. Choose a **From date** after the **To date**.
7. Type `?product=ZZ999` in the address.
8. Choose a product with no sales. Is it an error?
9. In **Low stock**, change the limit to **20**.
10. **Download** each CSV. Open `sales.csv`, add up the **total** column, and compare it with the page.
11. Run `python report_checks.py`.
12. **Log out**, and open `/sales-report/download`. Where do you go?
13. Run the tests: `pytest -v`

## Today's Git Task

Commit and push:
- ✅ The report pages (`web_app.py`, `store_reports.py`, `report_filters.py`, `templates/`, `static/`)
- ✅ The download feature (`csv_download.py`)
- ✅ The stock history (`stock_history.py`, `data/stock_history.json`, and the changed classes)
- ✅ The checks (`report_checks.py`, `tests/test_reports.py`)

Do **not** push:
- ❌ `.env` and `data/users.json`
- ❌ The CSV files that you downloaded

```bash
git add .
git commit -m "Add report pages, filters, CSV downloads, and result checks"
git push
```

---

## Day 28 Summary

- A **report** answers one question: sales, low stock, or stock history.
- Only **confirmed** orders are sales. Drafts and cancelled orders are not.
- Every stock change is saved with the **date** and the **reason**.
- Filters use **GET**, and they have clear **starting values**.
- A **wrong filter** is an error (400). An **empty report** is not an error (200).
- The page and the CSV use the **same rows**, so they always agree.
- We **make** the CSV in memory. We never send a file from the `data` folder.
- **Check the totals** in a second way before you trust a report.
