"""
Day 25: order workflow tests.

The client fixture (conftest.py) has 2 products:
PR101 Laptop (price 55000, stock 10) and PR102 Mouse (price 500, stock 50).
"""

import pytest


# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------

def stock_of(client, code: str) -> int:
    """Read the current stock of a product through the API."""
    return client.get(f"/products/{code}").get_json()["stock"]


@pytest.fixture
def order_id(client):
    """A draft order with 2 x Mouse and 1 x Laptop. Returns its ID."""
    order = client.post("/orders").get_json()

    client.post(f"/orders/{order['order_id']}/items", json={"code": "PR102", "quantity": 2})
    client.post(f"/orders/{order['order_id']}/items", json={"code": "PR101", "quantity": 1})

    return order["order_id"]


# ------------------------------------------------------------
# STOCK RECEIPTS
# ------------------------------------------------------------

def test_receive_stock(client):
    response = client.post("/stock-receipts", json={"code": "PR101", "quantity": 5})

    assert response.status_code == 200
    assert response.get_json()["product"]["stock"] == 15
    assert stock_of(client, "PR101") == 15


def test_receive_stock_missing_product(client):
    response = client.post("/stock-receipts", json={"code": "ZZ999", "quantity": 5})

    assert response.status_code == 404


def test_receive_zero_stock_is_rejected(client):
    response = client.post("/stock-receipts", json={"code": "PR101", "quantity": 0})

    assert response.status_code == 400
    assert stock_of(client, "PR101") == 10


# ------------------------------------------------------------
# CREATE ORDERS AND ADD ITEMS
# ------------------------------------------------------------

def test_create_order(client):
    response = client.post("/orders")

    assert response.status_code == 201
    assert response.get_json()["status"] == "Draft"
    assert response.get_json()["items"] == []


def test_add_item_uses_catalog_price(client):
    order = client.post("/orders").get_json()

    response = client.post(f"/orders/{order['order_id']}/items", json={"code": "PR102", "quantity": 2})

    item = response.get_json()["item"]

    assert response.status_code == 201
    assert item["unit_price"] == "500.00"
    assert item["line_total"] == "1000.00"


def test_client_cannot_send_a_price(client):
    order = client.post("/orders").get_json()

    response = client.post(
        f"/orders/{order['order_id']}/items",
        json={"code": "PR102", "quantity": 2, "price": 1}
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "Field not allowed: price"}


def test_add_missing_product(client):
    order = client.post("/orders").get_json()

    response = client.post(f"/orders/{order['order_id']}/items", json={"code": "ZZ999", "quantity": 1})

    assert response.status_code == 404


def test_add_zero_quantity(client):
    order = client.post("/orders").get_json()

    response = client.post(f"/orders/{order['order_id']}/items", json={"code": "PR102", "quantity": 0})

    assert response.status_code == 400


def test_view_missing_order(client):
    response = client.get("/orders/D9999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Draft order not found."}


def test_adding_items_does_not_change_stock(client, order_id):
    # Draft orders do not reduce stock.
    assert stock_of(client, "PR102") == 50
    assert client.get(f"/orders/{order_id}").get_json()["total"] == "56000.00"


# ------------------------------------------------------------
# CONFIRM
# ------------------------------------------------------------

def test_confirm_reduces_stock(client, order_id):
    response = client.post(f"/orders/{order_id}/confirm")

    assert response.status_code == 200
    assert response.get_json()["status"] == "Confirmed"
    assert stock_of(client, "PR102") == 48
    assert stock_of(client, "PR101") == 9


def test_confirm_twice_reduces_stock_once(client, order_id):
    client.post(f"/orders/{order_id}/confirm")

    response = client.post(f"/orders/{order_id}/confirm")

    assert response.status_code == 409
    assert stock_of(client, "PR102") == 48


def test_failed_confirm_changes_no_stock(client):
    order = client.post("/orders").get_json()
    order_id = order["order_id"]

    client.post(f"/orders/{order_id}/items", json={"code": "PR102", "quantity": 2})     # enough
    client.post(f"/orders/{order_id}/items", json={"code": "PR101", "quantity": 99})    # not enough

    response = client.post(f"/orders/{order_id}/confirm")

    assert response.status_code == 400
    assert response.get_json() == {"error": "PR101: Only 10 units are available."}

    # Check first, change later: the Mouse stock was NOT reduced either.
    assert stock_of(client, "PR102") == 50
    assert client.get(f"/orders/{order_id}").get_json()["status"] == "Draft"


def test_confirm_empty_order(client):
    order = client.post("/orders").get_json()

    response = client.post(f"/orders/{order['order_id']}/confirm")

    assert response.status_code == 400


def test_cannot_add_items_to_confirmed_order(client, order_id):
    client.post(f"/orders/{order_id}/confirm")

    response = client.post(f"/orders/{order_id}/items", json={"code": "PR102", "quantity": 1})

    assert response.status_code == 409


# ------------------------------------------------------------
# CANCEL
# ------------------------------------------------------------

def test_cancel_confirmed_order_restores_stock(client, order_id):
    client.post(f"/orders/{order_id}/confirm")

    response = client.post(f"/orders/{order_id}/cancel")

    assert response.status_code == 200
    assert response.get_json()["status"] == "Cancelled"
    assert stock_of(client, "PR102") == 50
    assert stock_of(client, "PR101") == 10


def test_cancel_twice_restores_stock_once(client, order_id):
    client.post(f"/orders/{order_id}/confirm")
    client.post(f"/orders/{order_id}/cancel")

    response = client.post(f"/orders/{order_id}/cancel")

    assert response.status_code == 409
    assert stock_of(client, "PR102") == 50


def test_cancel_draft_order_does_not_change_stock(client, order_id):
    response = client.post(f"/orders/{order_id}/cancel")

    assert response.status_code == 200
    assert stock_of(client, "PR102") == 50


def test_cannot_confirm_cancelled_order(client, order_id):
    client.post(f"/orders/{order_id}/cancel")

    response = client.post(f"/orders/{order_id}/confirm")

    assert response.status_code == 409
    assert stock_of(client, "PR102") == 50


def test_get_does_not_change_data(client, order_id):
    # GET only reads: confirming must use POST.
    response = client.get(f"/orders/{order_id}/confirm")

    assert response.status_code == 405
    assert client.get(f"/orders/{order_id}").get_json()["status"] == "Draft"
