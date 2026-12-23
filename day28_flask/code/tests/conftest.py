"""Shared test setup helpers (fixtures). pytest finds this file automatically."""

import json

import pytest
from werkzeug.security import generate_password_hash

from accounts import AccountManager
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


# Day 27: a practice account, only for the tests. Real accounts are in data/users.json.
TEST_USERNAME = "operator"
TEST_PASSWORD = "practice-password"
TEST_PASSWORD_HASH = generate_password_hash(TEST_PASSWORD)


@pytest.fixture
def visitor(products_file):
    """
    A Flask test client for a visitor who is NOT logged in (Day 27).
    It uses the temporary products file (2 products):
    PR101 Laptop (Electronics) and PR102 Mouse (Accessories).
    The real data folder is never touched.
    """

    import web_app

    # Give the app a store that reads (and saves to) the temporary folder.
    web_app.store = InventoryApp(products_file.parent)
    web_app.store.storage.load_data()

    # Day 27: use a practice account, in the temporary folder.
    web_app.app.config["SECRET_KEY"] = "only-for-tests"
    web_app.accounts = AccountManager(products_file.parent)
    web_app.accounts.users = {TEST_USERNAME: TEST_PASSWORD_HASH}

    # Day 26: switch the CSRF check off, so most tests can send a form without a token.
    web_app.app.config["WTF_CSRF_ENABLED"] = False

    return web_app.app.test_client()


@pytest.fixture
def client(visitor):
    """
    The same client, but the operator is already logged in.
    The tests of Days 23-26 use it, so they did not have to change.
    """

    with visitor.session_transaction() as session:
        session["username"] = TEST_USERNAME

    return visitor


@pytest.fixture
def csrf_client(client):
    """
    Day 26: the same client, but with the CSRF check ON, like the real app.
    """

    client.application.config["WTF_CSRF_ENABLED"] = True

    return client

