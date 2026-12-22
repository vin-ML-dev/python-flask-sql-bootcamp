"""Shared test setup helpers (fixtures). pytest finds this file automatically."""

import json

import pytest

from main import InventoryApp
from products import Product


@pytest.fixture
def sample_product():
    """
    A sample Product object.
    Each test gets a fresh, new object.
    """

    return Product("PR102", "Mouse", 500, 50, "Accessories")


@pytest.fixture
def app(tmp_path):
    """
    An InventoryApp with two practice products.

    tmp_path is a built-in pytest fixture: a new, empty folder for each test.
    The app uses it as its data folder, so the real data folder is never touched.
    """

    app = InventoryApp(data_folder=tmp_path)

    app.products.add_product("PR102", "Mouse", 500, 50, "Accessories")

    app.products.add_product("PR105", "USB Cable", 200, 20, "Accessories")

    return app


@pytest.fixture
def products_file(tmp_path):
    """
    A temporary products.json file with 2 products.
    """

    products = {
        "PR101": {"name": "Laptop", "price": 55000, "stock": 10, "category": "Electronics"},
        "PR102": {"name": "Mouse", "price": 500, "stock": 50, "category": "Accessories"}
    }

    path = tmp_path / "products.json"

    path.write_text(json.dumps(products), encoding="utf-8")

    return path


@pytest.fixture
def client(products_file):
    """
    Day 23-24: a Flask test client.
    It uses the temporary products file (2 products):
    PR101 Laptop (Electronics) and PR102 Mouse (Accessories).
    The real data folder is never touched.
    """

    import web_app

    # Give the app a store that reads (and saves to) the temporary folder.
    web_app.store = InventoryApp(products_file.parent)
    web_app.store.storage.load_data()

    # Day 26: switch the CSRF check off, so most tests can send a form without a token.
    web_app.app.config["WTF_CSRF_ENABLED"] = False

    return web_app.app.test_client()


@pytest.fixture
def csrf_client(client):
    """
    Day 26: the same client, but with the CSRF check ON, like the real app.
    """

    client.application.config["WTF_CSRF_ENABLED"] = True

    return client

