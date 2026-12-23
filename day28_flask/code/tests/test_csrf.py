"""
Day 26: tests for the Flask-WTF forms and the CSRF protection.

csrf_client (conftest.py) has the CSRF check ON, like the real app.
Products: PR101 Laptop (stock 10) and PR102 Mouse (stock 50).
"""

import re


def token_from(client, address: str) -> str:
    """Open a page and read the hidden CSRF token from its form."""
    page = client.get(address).text
    return re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page).group(1)


def stock_of(client, code: str) -> int:
    """Read the current stock of a product through the API."""
    return client.get(f"/products/{code}").get_json()["stock"]


def test_form_with_a_token_works(csrf_client):
    token = token_from(csrf_client, "/receive-stock")

    response = csrf_client.post("/receive-stock", data={"csrf_token": token, "code": "PR101", "quantity": "5"})

    assert response.status_code == 302
    assert stock_of(csrf_client, "PR101") == 15


def test_form_without_a_token_changes_nothing(csrf_client):
    response = csrf_client.post("/receive-stock", data={"code": "PR101", "quantity": "5"})

    assert "The CSRF token is missing." in response.text
    assert stock_of(csrf_client, "PR101") == 10


def test_form_with_a_wrong_token_changes_nothing(csrf_client):
    csrf_client.get("/receive-stock")

    response = csrf_client.post("/receive-stock", data={"csrf_token": "wrong", "code": "PR101", "quantity": "5"})

    assert "The CSRF token is invalid." in response.text
    assert stock_of(csrf_client, "PR101") == 10


def test_confirm_and_cancel_need_a_token(csrf_client):
    token = token_from(csrf_client, "/shop/PR102")
    csrf_client.post("/shop/PR102", data={"csrf_token": token, "quantity": "2", "order_id": ""})

    # Without a token: still a draft, and no stock is taken.
    csrf_client.post("/order-list/D1001/confirm")
    assert csrf_client.get("/orders/D1001").get_json()["status"] == "Draft"
    assert stock_of(csrf_client, "PR102") == 50

    # With a token.
    token = token_from(csrf_client, "/order-list/D1001")
    csrf_client.post("/order-list/D1001/confirm", data={"csrf_token": token})
    assert stock_of(csrf_client, "PR102") == 48

    # Cancel without a token: still confirmed.
    csrf_client.post("/order-list/D1001/cancel")
    assert csrf_client.get("/orders/D1001").get_json()["status"] == "Confirmed"
    assert stock_of(csrf_client, "PR102") == 48


def test_every_field_shows_its_own_error(client):
    response = client.post("/add-product", data={"code": "", "name": "", "price": "abc", "stock": "2.5"})

    assert "Product code cannot be empty." in response.text
    assert "Product name cannot be empty." in response.text
    assert "Price must be a number." in response.text
    assert "Stock must be a whole number." in response.text


def test_forms_with_nothing_in_them_do_not_crash(client):
    client.post("/shop/PR102", data={"quantity": "1", "order_id": ""})

    for address in ["/add-product", "/edit-product/PR102", "/add-supplier", "/add-customer", "/receive-stock", "/shop/PR102"]:
        assert client.post(address, data={}).status_code in (200, 302)
