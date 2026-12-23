"""
Day 25: tests for the order pages of the online store.

The client fixture (conftest.py) has 2 products:
PR101 Laptop (price 55000, stock 10) and PR102 Mouse (price 500, stock 50).
"""

import pytest


def stock_of(client, code: str) -> int:
    """Read the current stock of a product through the API."""
    return client.get(f"/products/{code}").get_json()["stock"]


@pytest.fixture
def order_id(client):
    """A draft order with 2 x Mouse, made with the "Add to order" form."""
    client.post("/shop/PR102", data={"quantity": "2", "order_id": ""})
    return "D1001"


# ------------------------------------------------------------
# RECEIVE STOCK
# ------------------------------------------------------------

def test_receive_stock_form(client):
    response = client.post("/receive-stock", data={"code": "PR101", "quantity": "5"})

    assert response.status_code == 302
    assert stock_of(client, "PR101") == 15


def test_receive_stock_errors(client):
    for quantity in ["0", "-3", "abc", "2.5", ""]:
        response = client.post("/receive-stock", data={"code": "PR101", "quantity": quantity})
        # Day 26: the error is shown under the box.
        assert 'class="field-error">Quantity' in response.text

    response = client.post("/receive-stock", data={"code": "ZZ999", "quantity": "5"})
    assert "Product not found." in response.text

    assert stock_of(client, "PR101") == 10


# ------------------------------------------------------------
# ADD TO ORDER
# ------------------------------------------------------------

def test_add_to_new_order(client):
    response = client.post("/shop/PR102", data={"quantity": "2", "order_id": ""})

    assert response.headers["Location"] == "/order-list/D1001"
    assert "Order total: Rs 1000.00" in client.get("/order-list/D1001").text

    # A draft does not change the stock.
    assert stock_of(client, "PR102") == 50


def test_add_to_the_same_order(client, order_id):
    client.post("/shop/PR101", data={"quantity": "1", "order_id": order_id})

    assert "Order total: Rs 56000.00" in client.get(f"/order-list/{order_id}").text
    assert len(client.get("/orders").get_json()) == 1


def test_wrong_quantity_makes_no_order(client):
    response = client.post("/shop/PR102", data={"quantity": "0", "order_id": ""})

    assert "Quantity must be a positive whole number." in response.text
    assert client.get("/orders").get_json() == []


def test_price_in_the_form_is_ignored(client):
    client.post("/shop/PR101", data={"quantity": "1", "order_id": "", "price": "1"})

    assert client.get("/orders/D1001").get_json()["total"] == "55000.00"


# ------------------------------------------------------------
# CONFIRM AND CANCEL
# ------------------------------------------------------------

def test_confirm_and_cancel_buttons(client, order_id):
    client.post(f"/order-list/{order_id}/confirm")
    assert stock_of(client, "PR102") == 48

    page = client.get(f"/order-list/{order_id}").text
    assert "Order confirmed." in page
    assert "Confirm order" not in page

    # The cancel page only asks. GET changes nothing.
    assert "2 x Mouse" in client.get(f"/order-list/{order_id}/cancel").text
    assert stock_of(client, "PR102") == 48

    client.post(f"/order-list/{order_id}/cancel")
    assert stock_of(client, "PR102") == 50
    assert "This order was cancelled." in client.get(f"/order-list/{order_id}").text
    assert "already cancelled" in client.get(f"/order-list/{order_id}/cancel").text


def test_repeated_actions_change_stock_once(client, order_id):
    client.post(f"/order-list/{order_id}/confirm")
    response = client.post(f"/order-list/{order_id}/confirm")

    assert "Only draft orders can be confirmed." in response.text
    assert stock_of(client, "PR102") == 48

    client.post(f"/order-list/{order_id}/cancel")
    response = client.post(f"/order-list/{order_id}/cancel")

    assert "Order is already cancelled." in response.text
    assert stock_of(client, "PR102") == 50


def test_failed_confirm_changes_no_stock(client, order_id):
    client.post("/shop/PR101", data={"quantity": "99", "order_id": order_id})

    response = client.post(f"/order-list/{order_id}/confirm")

    assert "PR101: Only 10 units are available." in response.text
    assert stock_of(client, "PR101") == 10
    assert stock_of(client, "PR102") == 50


def test_cannot_add_to_a_confirmed_order(client, order_id):
    client.post(f"/order-list/{order_id}/confirm")

    response = client.post("/shop/PR102", data={"quantity": "1", "order_id": order_id})

    assert "Items can only be added to draft orders." in response.text


def test_get_cannot_confirm(client, order_id):
    # Opening the address in a browser sends GET, and GET only reads.
    assert client.get(f"/order-list/{order_id}/confirm").status_code == 405
    assert stock_of(client, "PR102") == 50


def test_missing_order_page(client):
    assert client.get("/order-list/D9999").status_code == 404
    assert client.post("/order-list/D9999/confirm").status_code == 404
