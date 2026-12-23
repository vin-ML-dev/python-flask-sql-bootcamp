"""
Day 23: tests for the GET routes.

Flask's test client sends requests to the app without starting a server.
The client fixture is in conftest.py (Day 24), so every test file can use it.
"""


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_list_products(client):
    response = client.get("/products")

    # Day 24: the list is inside "products", with page information.
    assert response.status_code == 200
    assert len(response.get_json()["products"]) == 2


def test_list_products_by_category(client):
    response = client.get("/products?category=Accessories")

    products = response.get_json()["products"]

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
