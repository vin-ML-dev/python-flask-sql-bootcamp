"""
Day 27: tests for the "Create account" page.

visitor (conftest.py) is NOT logged in, and the store has one account: operator.
new_store has no accounts, like the first time we run the app.
"""

import pytest

import web_app
from accounts import AccountManager

NEW_ACCOUNT = {"username": "Ravi", "password": "ravi-password", "password_again": "ravi-password"}


@pytest.fixture
def new_store(visitor):
    web_app.accounts.users = {}
    return visitor


# ------------------------------------------------------------
# THE FIRST ACCOUNT
# ------------------------------------------------------------

def test_first_run_goes_to_create_account(new_store):
    assert new_store.get("/login").headers["Location"] == "/signup"
    assert "Create the first one" in new_store.get("/signup").text


def test_create_the_first_account(new_store, products_file):
    response = new_store.post("/signup", data=NEW_ACCOUNT)

    # Logged in, and sent to the shop.
    assert response.headers["Location"] == "/"
    assert new_store.get("/order-list").status_code == 200

    # The file has the hash, not the password.
    saved = (products_file.parent / "users.json").read_text(encoding="utf-8")
    assert "ravi" in saved
    assert "ravi-password" not in saved

    # After a restart, the account still works.
    assert AccountManager(products_file.parent).check_login("ravi", "ravi-password")


def test_log_in_with_the_new_account(new_store):
    new_store.post("/signup", data=NEW_ACCOUNT)
    new_store.post("/logout")
    assert new_store.get("/order-list").status_code == 302

    # Capital letters in the username do not matter.
    new_store.post("/login", data={"username": "RAVI", "password": "ravi-password"})
    assert new_store.get("/order-list").status_code == 200


# ------------------------------------------------------------
# MORE ACCOUNTS
# ------------------------------------------------------------

def test_visitor_cannot_create_a_second_account(visitor):
    assert visitor.get("/signup").headers["Location"] == "/login"

    visitor.post("/signup", data=NEW_ACCOUNT)
    assert list(web_app.accounts.users) == ["operator"]


def test_operator_creates_another_account(client):
    response = client.post("/signup", data=NEW_ACCOUNT)

    assert response.headers["Location"] == "/accounts"

    page = client.get("/accounts").text
    assert "ravi" in page
    assert "operator (you)" in page
    assert "scrypt" not in page


# ------------------------------------------------------------
# WRONG VALUES
# ------------------------------------------------------------

def test_wrong_values_create_nothing(client):
    def error_for(**changes):
        return client.post("/signup", data={**NEW_ACCOUNT, **changes}).text

    assert "Username cannot be empty." in error_for(username="")
    assert "only letters and numbers" in error_for(username="ravi kumar")
    assert "already taken" in error_for(username="OPERATOR")
    assert "8 to 128 characters" in error_for(password="short", password_again="short")
    assert "The passwords are different." in error_for(password_again="something-else")
    assert client.post("/signup", data={}).status_code == 200

    assert list(web_app.accounts.users) == ["operator"]


def test_old_session_of_a_removed_account(client):
    web_app.accounts.users = {"someone": "hash"}

    assert client.get("/order-list").headers["Location"] == "/login"
