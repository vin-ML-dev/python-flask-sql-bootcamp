"""
Day 24: tests for creating and updating products, and for pagination.

The client fixture (conftest.py) has 2 products: PR101 Laptop and PR102 Mouse.
"""


NEW_PRODUCT = {
    "code": "PR110",
    "name": "Tablet",
    "price": 15000,
    "stock": 5,
    "category": "Electronics"
}


# ------------------------------------------------------------
# POST /products
# ------------------------------------------------------------

def test_create_product(client):
    response = client.post("/products", json=NEW_PRODUCT)

    assert response.status_code == 201
    assert response.get_json()["code"] == "PR110"

    # The new product can now be read.
    assert client.get("/products/PR110").status_code == 200


def test_create_product_is_saved(client, products_file):
    client.post("/products", json=NEW_PRODUCT)

    # save_data() wrote it to the (temporary) products.json file.
    assert "PR110" in products_file.read_text(encoding="utf-8")


def test_create_duplicate_code(client):
    product = dict(NEW_PRODUCT)
    product["code"] = "PR102"

    response = client.post("/products", json=product)

    assert response.status_code == 409
    assert response.get_json() == {"error": "Product code already exists."}


def test_create_missing_field(client):
    product = dict(NEW_PRODUCT)
    del product["price"]

    response = client.post("/products", json=product)

    assert response.status_code == 400
    assert response.get_json() == {"error": "Missing field: price"}


def test_create_wrong_type(client):
    product = dict(NEW_PRODUCT)
    product["price"] = "fifteen thousand"

    response = client.post("/products", json=product)

    assert response.status_code == 400
    assert response.get_json() == {"error": "price must be a number."}


def test_create_field_not_allowed(client):
    product = dict(NEW_PRODUCT)
    product["colour"] = "black"

    response = client.post("/products", json=product)

    assert response.status_code == 400
    assert response.get_json() == {"error": "Field not allowed: colour"}


def test_create_negative_price(client):
    product = dict(NEW_PRODUCT)
    product["price"] = -5

    response = client.post("/products", json=product)

    # add_product() (Day 8 rule, reused) rejects it.
    assert response.status_code == 400
    assert response.get_json() == {"error": "Price must be greater than zero."}


def test_create_without_json_body(client):
    response = client.post("/products", data="hello")

    assert response.status_code == 400
    assert response.get_json() == {"error": "Request body must be a JSON object."}


# ------------------------------------------------------------
# PATCH /products/<code>
# ------------------------------------------------------------

def test_update_price(client):
    response = client.patch("/products/PR102", json={"price": 550})

    data = response.get_json()

    assert response.status_code == 200
    assert data["price"] == 550
    assert data["name"] == "Mouse"        # not sent, so not changed
    assert data["stock"] == 50            # not changed


def test_update_missing_product(client):
    response = client.patch("/products/ZZ999", json={"price": 550})

    assert response.status_code == 404
    assert response.get_json() == {"error": "Product not found."}


def test_update_stock_is_not_allowed(client):
    response = client.patch("/products/PR102", json={"stock": 999})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Field not allowed: stock"}

    # Stock is unchanged.
    assert client.get("/products/PR102").get_json()["stock"] == 50


def test_update_with_no_fields(client):
    response = client.patch("/products/PR102", json={})

    assert response.status_code == 400
    assert response.get_json() == {"error": "No fields to update."}


# ------------------------------------------------------------
# PAGINATION: GET /products?page=&per_page=
# ------------------------------------------------------------

def test_pages(client):
    first = client.get("/products?page=1&per_page=1").get_json()
    second = client.get("/products?page=2&per_page=1").get_json()

    assert first["products"][0]["code"] == "PR101"
    assert second["products"][0]["code"] == "PR102"
    assert first["total"] == 2


def test_page_after_the_last_page_is_empty(client):
    response = client.get("/products?page=3&per_page=1")

    assert response.status_code == 200
    assert response.get_json()["products"] == []


def test_invalid_page(client):
    assert client.get("/products?page=0").status_code == 400
    assert client.get("/products?page=abc").status_code == 400
    assert client.get("/products?per_page=100").status_code == 400
