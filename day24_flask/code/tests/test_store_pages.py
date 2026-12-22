"""
Day 24: tests for the online store (HTML pages).

The client fixture (conftest.py) has 2 products: PR101 Laptop and PR102 Mouse.
response.text is the HTML that the browser receives.
client.post(address, data={...}) sends a form, like clicking the button.
"""


NEW_PRODUCT = {"code": "pr110", "name": "Tablet", "price": "15000", "stock": "5", "category": "Electronics"}


def test_shop_shows_products(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Laptop" in response.text
    assert "Mouse" in response.text


def test_shop_category(client):
    response = client.get("/?category=Accessories")

    assert "Mouse" in response.text
    assert "Laptop" not in response.text


def test_shop_pages(client):
    # Add 2 more products: 4 products, 3 on each page.
    client.post("/add-product", data=NEW_PRODUCT)
    client.post("/add-product", data={**NEW_PRODUCT, "code": "PR111", "name": "Webcam"})

    first = client.get("/")
    second = client.get("/?page=2")

    assert "Webcam" not in first.text
    assert "Next" in first.text
    assert "Webcam" in second.text
    assert "Next" not in second.text


def test_product_page(client):
    response = client.get("/shop/PR102")

    assert response.status_code == 200
    assert "Rs 500.00" in response.text


def test_missing_product_page(client):
    response = client.get("/shop/ZZ999")

    assert response.status_code == 404
    assert "Product not found" in response.text


def test_add_product_form(client, products_file):
    response = client.post("/add-product", data=NEW_PRODUCT)

    # 302: the browser is sent to the new product's page.
    assert response.status_code == 302
    assert response.headers["Location"] == "/shop/PR110"

    # The page AND the API see the new product, and it is saved in the file.
    assert client.get("/shop/PR110").status_code == 200
    assert client.get("/products/PR110").get_json()["price"] == 15000
    assert "PR110" in products_file.read_text(encoding="utf-8")


def test_add_product_errors(client):
    def error_for(**changes):
        return client.post("/add-product", data={**NEW_PRODUCT, **changes}).text

    assert "Product code already exists." in error_for(code="PR102")
    assert "Product name cannot be empty." in error_for(name="")
    assert "Price must be a number." in error_for(price="abc")
    assert "Price must be a number." in error_for(price="nan")
    assert "Price must be greater than zero." in error_for(price="0")
    assert "Stock must be a whole number." in error_for(stock="2.5")

    # What the user typed is still in the form.
    assert 'value="Tablet"' in error_for(price="abc")

    # Nothing was added.
    assert client.get("/products").get_json()["total"] == 2


def test_edit_product_form(client):
    assert 'value="Mouse"' in client.get("/edit-product/PR102").text

    client.post("/edit-product/PR102", data={"name": "Wireless Mouse", "price": "650", "category": "Accessories"})

    product = client.get("/products/PR102").get_json()

    assert product["name"] == "Wireless Mouse"
    assert product["price"] == 650
    assert product["stock"] == 50


def test_edit_form_cannot_change_stock(client):
    client.post("/edit-product/PR102", data={"name": "Mouse", "price": "500", "category": "Accessories", "stock": "999"})

    assert client.get("/products/PR102").get_json()["stock"] == 50


def test_add_supplier_and_customer(client):
    client.post("/add-supplier", data={"code": "SUP01", "name": "Cable Mart", "phone": "9988776655"})
    client.post("/add-customer", data={"code": "CUS01", "name": "Neha Singh", "phone": "9000033333"})

    page = client.get("/contacts").text

    assert "Cable Mart" in page
    assert "Neha Singh" in page


def test_html_in_a_name_is_shown_as_text(client):
    client.post("/add-product", data={**NEW_PRODUCT, "name": "<b>Bold</b>"})

    page = client.get("/shop/PR110").text

    assert "<b>Bold</b>" not in page
    assert "&lt;b&gt;Bold&lt;/b&gt;" in page
