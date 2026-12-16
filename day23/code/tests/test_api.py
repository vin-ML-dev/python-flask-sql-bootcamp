"""
Day 23: tests for the Flask app.

Flask's test client sends requests to the app without starting a server.
"""

import pytest

import web_app
from main import InventoryApp


@pytest.fixture
def client(products_file):
    """
    A test client that uses the temporary products file (2 products):
    PR101 Laptop (Electronics) and PR102 Mouse (Accessories).
    The real data folder is never touched.
    """

    # Give the app a store that reads the temporary folder.
    web_app.store = InventoryApp(products_file.parent)
    web_app.store.storage.load_data()

    return web_app.app.test_client()


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_list_products(client):
    response = client.get("/products")

    assert response.status_code == 200
    assert len(response.get_json()) == 2


def test_list_products_by_category(client):
    response = client.get("/products?category=Accessories")

    products = response.get_json()

    assert len(products) == 1
    assert products[0]["code"] == "PR102"


def test_view_product(client):
    response = client.get("/products/pr102")

    assert response.status_code == 200
    assert response.get_json()["name"] == "Mouse"


def test_view_missing_product(client):
    response = client.get("/products/ZZ999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Product not found."}
