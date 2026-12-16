"""
Day 23-24: our store as a web app, with Flask.

Run:  python web_app.py
Then open: http://127.0.0.1:5000/health

Day 24 adds:
    POST  /products           create a product
    PATCH /products/<code>    update a product
    GET   /products?page=2    pages of products
    Suppliers and customers
"""

from flask import Flask, jsonify, request

from api_checks import (
    check_allowed_fields,
    check_number,
    check_required_fields,
    check_text,
    check_whole_number,
    get_json_body,
    read_page_settings
)
from main import InventoryApp


# Create the Flask app.
app = Flask(__name__)

# Create our store (the same classes as the menu) and load the data.
store = InventoryApp()
store.storage.load_data()


def product_to_json(product):
    """
    Turn a Product object into a dictionary, including its code.
    """

    data = product.to_dict()
    data["code"] = product.code
    return data


def contact_to_json(contact):
    """
    Turn a Contact object (supplier or customer) into a dictionary, including its code.
    """

    data = contact.to_dict()
    data["code"] = contact.code
    return data


# ============================================================
# PRODUCTS: READ (GET)
# ============================================================

# GET /health
# Check that the app is running.
@app.get("/health")
def health():
    return jsonify({"status": "ok"})


# GET /products
# GET /products?category=Accessories
# GET /products?page=2&per_page=5
# List products, one page at a time.
@app.get("/products")
def list_products():
    try:
        page, per_page = read_page_settings()
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    category = request.args.get("category")

    products = []
    for product in store.data.inventory.values():
        if category is None or product.category.lower() == category.lower():
            products.append(product_to_json(product))

    # Take only one page of products (slicing, Day 4).
    start = (page - 1) * per_page
    end = start + per_page

    return jsonify({
        "products": products[start:end],
        "page": page,
        "per_page": per_page,
        "total": len(products)
    })


# GET /products/PR102
# View one product. 404 if it does not exist.
@app.get("/products/<code>")
def view_product(code):
    product = store.products.find_product(code)

    if product is None:
        return jsonify({"error": "Product not found."}), 404

    return jsonify(product_to_json(product))


# ============================================================
# PRODUCTS: CREATE (POST)
# ============================================================

# POST /products
# Body: {"code": "PR110", "name": "Tablet", "price": 15000, "stock": 5, "category": "Electronics"}
@app.post("/products")
def create_product():
    # STEP 1: Check the incoming JSON.
    try:
        data = get_json_body()
        check_allowed_fields(data, ["code", "name", "price", "stock", "category"])
        check_required_fields(data, ["code", "name", "price", "stock"])
        check_text(data, "code")
        check_text(data, "name")
        check_number(data, "price")
        check_whole_number(data, "stock")
        check_text(data, "category")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # STEP 2: The code must be new. 409 Conflict if it already exists.
    if store.products.find_product(data["code"]) is not None:
        return jsonify({"error": "Product code already exists."}), 409

    # STEP 3: Add it. add_product() checks the name, price > 0, and stock >= 0.
    try:
        store.products.add_product(
            data["code"],
            data["name"],
            data["price"],
            data["stock"],
            data.get("category", "General")
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # STEP 4: Save to the files, then send back the new product.
    store.storage.save_data()

    product = store.products.find_product(data["code"])
    return jsonify(product_to_json(product)), 201


# ============================================================
# PRODUCTS: UPDATE (PATCH)
# ============================================================

# PATCH /products/PR102
# Body: {"price": 550}
# Update only the fields that are sent: name, price, category.
# Stock is NOT allowed here (stock changes only when stock is received).
@app.patch("/products/<code>")
def update_product(code):
    # STEP 1: The product must exist.
    product = store.products.find_product(code)

    if product is None:
        return jsonify({"error": "Product not found."}), 404

    # STEP 2: Check the incoming JSON.
    try:
        data = get_json_body()
        check_allowed_fields(data, ["name", "price", "category"])
        if len(data) == 0:
            raise ValueError("No fields to update.")
        check_text(data, "name")
        check_number(data, "price")
        check_text(data, "category")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # STEP 3: Fields that are not sent keep their current values.
    # update_product() checks the name and the price.
    try:
        store.products.update_product(
            product.code,
            data.get("name", product.name),
            data.get("price", product.price),
            data.get("category", product.category)
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    # STEP 4: Save to the files, then send back the updated product.
    store.storage.save_data()

    return jsonify(product_to_json(product))


# ============================================================
# SUPPLIERS (PROVIDED)
# ============================================================

# GET /suppliers
@app.get("/suppliers")
def list_suppliers():
    suppliers = []
    for supplier in store.data.suppliers.values():
        suppliers.append(contact_to_json(supplier))

    return jsonify(suppliers)


# GET /suppliers/SUP01
@app.get("/suppliers/<code>")
def view_supplier(code):
    supplier = store.suppliers.find_contact(code)

    if supplier is None:
        return jsonify({"error": "Supplier not found."}), 404

    return jsonify(contact_to_json(supplier))


# POST /suppliers
# Body: {"code": "SUP03", "name": "Cable Mart", "phone": "9988776655"}
@app.post("/suppliers")
def create_supplier():
    try:
        data = get_json_body()
        check_allowed_fields(data, ["code", "name", "phone", "email"])
        check_required_fields(data, ["code", "name", "phone"])
        check_text(data, "code")
        check_text(data, "name")
        check_text(data, "phone")
        check_text(data, "email")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if store.suppliers.find_contact(data["code"]) is not None:
        return jsonify({"error": "Supplier code already exists."}), 409

    try:
        supplier = store.suppliers.add_contact(
            data["code"],
            data["name"],
            data["phone"],
            data.get("email", "")
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    store.storage.save_data()

    return jsonify(contact_to_json(supplier)), 201


# ============================================================
# CUSTOMERS (ADAPTED: copied from the supplier routes,
#            with "supplier" changed to "customer")
# ============================================================

# GET /customers
@app.get("/customers")
def list_customers():
    customers = []
    for customer in store.data.customers.values():
        customers.append(contact_to_json(customer))

    return jsonify(customers)


# GET /customers/CUS01
@app.get("/customers/<code>")
def view_customer(code):
    customer = store.customers.find_contact(code)

    if customer is None:
        return jsonify({"error": "Customer not found."}), 404

    return jsonify(contact_to_json(customer))


# POST /customers
# Body: {"code": "CUS03", "name": "Neha Singh", "phone": "9000033333"}
@app.post("/customers")
def create_customer():
    try:
        data = get_json_body()
        check_allowed_fields(data, ["code", "name", "phone", "email"])
        check_required_fields(data, ["code", "name", "phone"])
        check_text(data, "code")
        check_text(data, "name")
        check_text(data, "phone")
        check_text(data, "email")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if store.customers.find_contact(data["code"]) is not None:
        return jsonify({"error": "Customer code already exists."}), 409

    try:
        customer = store.customers.add_contact(
            data["code"],
            data["name"],
            data["phone"],
            data.get("email", "")
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    store.storage.save_data()

    return jsonify(contact_to_json(customer)), 201


# Start the web server.
if __name__ == "__main__":
    app.run(debug=True)
