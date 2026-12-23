"""
Day 28: tests for the reports, the filters, and the CSV downloads.

client (conftest.py) is logged in. The store has 2 products:
PR101 Laptop (price 55000, stock 10) and PR102 Mouse (price 500, stock 50).
"""

import csv
from io import StringIO

import pytest

import web_app

REPORTS = ["/sales-report", "/stock-history", "/low-stock"]


def read_csv(response) -> list:
    """Turn a downloaded CSV file back into a list of dictionaries."""
    return list(csv.DictReader(StringIO(response.data.decode("utf-8-sig"))))


def make_order(client, items: dict) -> str:
    """Make a draft order, like {"PR102": 2}. Return its ID."""
    order_id = client.post("/orders").get_json()["order_id"]
    for code, quantity in items.items():
        client.post(f"/orders/{order_id}/items", json={"code": code, "quantity": quantity})
    return order_id


@pytest.fixture
def sales(client):
    """
    D1001: 2 x Mouse + 1 x Laptop, confirmed, on 2026-11-05
    D1002: 1 x Mouse, confirmed, on 2026-11-20
    D1003: 5 x Mouse, confirmed, then cancelled
    D1004: 9 x Mouse, still a draft
    """

    for items in [{"PR102": 2, "PR101": 1}, {"PR102": 1}, {"PR102": 5}]:
        client.post(f"/orders/{make_order(client, items)}/confirm")

    client.post("/orders/D1003/cancel")
    make_order(client, {"PR102": 9})

    orders = web_app.store.data.draft_orders
    orders[0].created_at = "2026-11-05 10:00:00"
    orders[1].created_at = "2026-11-20 23:59:59"

    return client


# ------------------------------------------------------------
# SALES REPORT
# ------------------------------------------------------------

def test_sales_totals(sales):
    page = sales.get("/sales-report?from_date=2026-11-01&to_date=2026-11-30").text

    # Drafts and cancelled orders are not counted. An order with 2 products counts once.
    assert "<strong>2</strong> orders" in page
    assert "<strong>4</strong> units sold" in page
    assert "Rs 56500.00" in page
    assert "D1003" not in page
    assert "D1004" not in page


def test_sales_date_filter_includes_both_days(sales):
    page = sales.get("/sales-report?from_date=2026-11-05&to_date=2026-11-20").text
    assert "D1001" in page and "D1002" in page

    page = sales.get("/sales-report?from_date=2026-11-06&to_date=2026-11-19").text
    assert "No sales for these filters." in page


def test_sales_product_filter(sales):
    page = sales.get("/sales-report?from_date=2026-11-01&to_date=2026-11-30&product=PR102").text

    assert "<strong>3</strong> units sold" in page
    assert "Rs 1500.00" in page


def test_menu_orders_are_in_the_report(client):
    order = web_app.store.orders.place_order("PR102", 4, 10)     # 10% discount
    web_app.store.orders.return_product(order.order_id, 1)

    page = client.get("/sales-report").text

    # 3 units kept: 3 x 500 - 10% = 1350
    assert "<strong>3</strong> units sold" in page
    assert "Rs 1350.00" in page


def test_sales_download_has_the_same_totals(sales):
    response = sales.get("/sales-report/download?from_date=2026-11-01&to_date=2026-11-30")
    rows = read_csv(response)

    assert response.mimetype == "text/csv"
    assert "sales.csv" in response.headers["Content-Disposition"]
    assert sum(int(row["quantity"]) for row in rows) == 4
    assert sum(float(row["total"]) for row in rows) == 56500


# ------------------------------------------------------------
# LOW STOCK
# ------------------------------------------------------------

def test_low_stock(client):
    # Starting limit: 10
    page = client.get("/low-stock").text
    assert "Laptop" in page and "Mouse" not in page

    # Lowest stock first
    rows = read_csv(client.get("/low-stock/download?limit=50"))
    assert [row["code"] for row in rows] == ["PR101", "PR102"]

    assert "No low stock." in client.get("/low-stock?limit=0").text


# ------------------------------------------------------------
# STOCK HISTORY
# ------------------------------------------------------------

def test_every_stock_change_is_in_the_history(client):
    client.post("/stock-receipts", json={"code": "PR101", "quantity": 5})
    order_id = make_order(client, {"PR101": 2})
    client.post(f"/orders/{order_id}/confirm")
    client.post(f"/orders/{order_id}/cancel")

    rows = read_csv(client.get("/stock-history/download?product=PR101"))

    # Newest first
    assert [(row["change"], row["stock_after"], row["reason"]) for row in rows] == [
        ("2", "15", "Order D1001 cancelled"),
        ("-2", "13", "Order D1001"),
        ("5", "15", "Stock received"),
        ("10", "10", "Opening stock"),
    ]


def test_failed_confirm_adds_no_history(client):
    order_id = make_order(client, {"PR102": 1, "PR101": 99})
    client.post(f"/orders/{order_id}/confirm")

    assert len(web_app.store.data.stock_history) == 2      # only the 2 opening rows


def test_history_always_adds_up_to_the_stock(client):
    store = web_app.store
    client.post("/products", json={"code": "PR110", "name": "Tablet", "price": 100, "stock": 7})
    order = store.orders.place_order("PR110", 3)
    store.orders.cancel_order(order.order_id)
    order = store.orders.place_order("PR102", 4)
    store.orders.return_product(order.order_id, 1)
    client.post(f"/orders/{make_order(client, {'PR102': 2, 'PR101': 1})}/confirm")

    # Delete a product, and add it again with the same code.
    store.products.delete_product("PR110")
    store.products.add_product("PR110", "Tablet", 100, 4)

    # Save, and load again, like a restart.
    store.storage.save_data()
    store.storage.load_data()

    for code, product in store.data.inventory.items():
        changes = [change.change for change in store.data.stock_history if change.code == code]
        assert sum(changes) == product.stock


# ------------------------------------------------------------
# WRONG FILTERS
# ------------------------------------------------------------

@pytest.mark.parametrize("report", ["/sales-report", "/stock-history"])
@pytest.mark.parametrize("filters, message", [
    ("from_date=abc", "From date must be a real date"),
    ("to_date=2026-02-30", "To date must be a real date"),
    ("from_date=2026-12-10&to_date=2026-12-01", "From date cannot be after To date."),
    ("product=ZZ999", "Product not found."),
])
def test_wrong_filters(client, report, filters, message):
    response = client.get(f"{report}?{filters}")

    assert response.status_code == 400
    assert message in response.text
    assert "Download CSV" not in response.text

    # The download goes back to the page, which shows the message.
    response = client.get(f"{report}/download?{filters}", follow_redirects=True)
    assert message in response.text


def test_wrong_limit(client):
    assert "Limit must be a whole number." in client.get("/low-stock?limit=abc").text
    assert "Limit cannot be negative." in client.get("/low-stock?limit=-1").text


# ------------------------------------------------------------
# PRIVATE DATA
# ------------------------------------------------------------

def test_reports_need_a_login(visitor):
    for report in REPORTS:
        assert visitor.get(report).headers["Location"] == "/login"
        assert visitor.get(f"{report}/download").headers["Location"] == "/login"


def test_data_files_cannot_be_opened(client):
    for address in ["/data/users.json", "/static/../data/users.json", "/static/%2e%2e/data/products.json", "/users.json"]:
        assert client.get(address).status_code == 404


def test_formula_in_a_name_becomes_text(client):
    client.post("/products", json={"code": "PR111", "name": "=1+1", "price": 1, "stock": 0})

    rows = read_csv(client.get("/low-stock/download"))

    assert rows[0]["product"] == "'=1+1"
