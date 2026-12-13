"""
Day 23: first automated tests for the Flask app (GET routes).

Flask's test client sends requests to the app without starting a server.
The client fixture is in conftest.py. It uses a temporary data folder,
so the real data is never touched.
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

    assert response.status_code == 200
    assert len(products) == 1
    assert products[0]["code"] == "PR102"


def test_view_product(client):
    response = client.get("/products/pr102")

    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert response.get_json() == {
        "code": "PR102",
        "name": "Mouse",
        "price": 500,
        "stock": 50,
        "category": "Accessories"
    }


def test_view_missing_product(client):
    response = client.get("/products/ZZ999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Product not found."}
