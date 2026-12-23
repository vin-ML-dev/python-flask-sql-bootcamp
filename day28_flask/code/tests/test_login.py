"""
Day 27: tests for login, logout, and protection.

visitor (conftest.py) is NOT logged in.
client is the same, but the operator is already logged in.
"""

import re
from pathlib import Path

from werkzeug.security import check_password_hash

import web_app

LOGIN = {"username": "operator", "password": "practice-password"}


def stock_of(client, code: str) -> int:
    """Read the current stock of a product through the API."""
    return client.get(f"/products/{code}").get_json()["stock"]


def token_from(client, address: str) -> str:
    """Open a page and read the hidden CSRF token from it."""
    page = client.get(address).text
    return re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page).group(1)


# ------------------------------------------------------------
# SIGNED-OUT ACCESS
# ------------------------------------------------------------

def test_visitor_can_look_at_products(visitor):
    for address in ["/", "/shop/PR102", "/health", "/products", "/products/PR102", "/static/style.css"]:
        assert visitor.get(address).status_code == 200


def test_visitor_does_not_see_operator_links(visitor):
    page = visitor.get("/shop/PR102").text

    assert "Log in" in page
    assert "Add to order" not in page
    assert "Edit product" not in page


def test_every_other_route_needs_a_login(visitor):
    """
    Goes through ALL the routes of the app.
    If we add a new route later and it is not protected, this test fails.
    """

    checked = 0

    for rule in web_app.app.url_map.iter_rules():
        address = rule.rule.replace("<code>", "PR102").replace("<order_id>", "D1001")

        for method in rule.methods & {"GET", "POST", "PATCH"}:
            if rule.endpoint in ["static", "login_page"]:
                continue
            if method == "GET" and rule.endpoint in web_app.PUBLIC_ROUTES:
                continue

            response = visitor.open(address, method=method)

            if rule.endpoint.endswith("_page"):
                assert response.status_code == 302, address
                assert response.headers["Location"] == "/login"
            else:
                assert response.status_code == 401, address
                assert response.get_json() == {"error": "Please log in first."}

            checked += 1

    assert checked > 20


def test_visitor_cannot_change_stock(visitor):
    visitor.post("/receive-stock", data={"code": "PR101", "quantity": "5"})
    visitor.post("/stock-receipts", json={"code": "PR101", "quantity": 5})

    assert stock_of(visitor, "PR101") == 10


def test_unknown_address_is_404(visitor):
    assert visitor.get("/nothing-here").status_code == 404


# ------------------------------------------------------------
# LOGIN AND LOGOUT
# ------------------------------------------------------------

def test_wrong_login(visitor):
    for change in [{"password": "wrong-password"}, {"username": "someone"}]:
        response = visitor.post("/login", data={**LOGIN, **change})
        assert "Wrong username or password." in response.text

    # Still not logged in.
    assert visitor.get("/order-list").status_code == 302


def test_login_then_logout(visitor):
    response = visitor.post("/login", data=LOGIN)
    assert response.headers["Location"] == "/"
    assert visitor.get("/order-list").status_code == 200

    visitor.post("/logout")
    assert visitor.get("/order-list").status_code == 302


def test_a_changed_session_is_ignored(visitor):
    # A person writes their own cookie, without knowing the SECRET_KEY.
    visitor.set_cookie("session", "eyJ1c2VybmFtZSI6Im9wZXJhdG9yIn0.fake.seal")

    assert visitor.get("/order-list").status_code == 302


def test_password_hash_hides_the_password(visitor):
    password_hash = web_app.accounts.users["operator"]

    assert LOGIN["password"] not in password_hash
    assert check_password_hash(password_hash, LOGIN["password"])
    assert not check_password_hash(password_hash, "wrong-password")


# ------------------------------------------------------------
# CSRF: A LOGIN IS NOT ENOUGH, A CHANGE ALSO NEEDS A TOKEN
# ------------------------------------------------------------

def test_missing_token_page(csrf_client):
    response = csrf_client.post("/receive-stock", data={"code": "PR101", "quantity": "5"})

    assert response.status_code == 400
    assert "The CSRF token is missing." in response.text
    assert stock_of(csrf_client, "PR101") == 10


def test_missing_token_api(csrf_client):
    response = csrf_client.post("/stock-receipts", json={"code": "PR101", "quantity": 5})

    assert response.status_code == 400
    assert response.get_json() == {"error": "The CSRF token is missing."}
    assert stock_of(csrf_client, "PR101") == 10


def test_api_with_a_token(csrf_client):
    token = csrf_client.get("/csrf-token").get_json()["csrf_token"]

    response = csrf_client.post(
        "/stock-receipts",
        json={"code": "PR101", "quantity": 5},
        headers={"X-CSRFToken": token}
    )

    assert response.status_code == 200
    assert stock_of(csrf_client, "PR101") == 15


# ------------------------------------------------------------
# THE COMPLETE WORKFLOW, WITH A REAL LOGIN AND REAL TOKENS
# ------------------------------------------------------------

def test_signed_in_order_workflow(visitor):
    visitor.application.config["WTF_CSRF_ENABLED"] = True

    # 1. Log in.
    visitor.post("/login", data={**LOGIN, "csrf_token": token_from(visitor, "/login")})

    # 2. Make an order.
    token = token_from(visitor, "/shop/PR102")
    visitor.post("/shop/PR102", data={"quantity": "2", "order_id": "", "csrf_token": token})

    # 3. Confirm it: stock goes down.
    visitor.post("/order-list/D1001/confirm", data={"csrf_token": token})
    assert stock_of(visitor, "PR102") == 48

    # 4. Cancel it: stock comes back.
    visitor.post("/order-list/D1001/cancel", data={"csrf_token": token})
    assert stock_of(visitor, "PR102") == 50


# ------------------------------------------------------------
# SECRETS
# ------------------------------------------------------------

def test_secret_files_are_ignored_by_git():
    gitignore = Path(web_app.__file__).parent / ".gitignore"

    lines = gitignore.read_text(encoding="utf-8").splitlines()

    assert ".env" in lines
    assert "data/users.json" in lines
