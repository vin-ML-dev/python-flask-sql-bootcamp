"""
Day 23-24: our product API routes.

A Blueprint is a group of routes in its own file.
The provided starter (web_app.py) connects it to the app.

REST style:
    GET   /products          read many (with pages)
    GET   /products/<code>   read one
    POST  /products          create one
    PATCH /products/<code>   update one
"""

from flask import Blueprint, current_app, jsonify, request

from api_checks import (
    check_allowed_fields,
    check_number,
    check_required_fields,
    check_text,
    check_whole_number,
    get_json_body,
    read_page_settings
)
from products import Product


api = Blueprint("api", __name__)


# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------

def get_store():
    """
    Return the InventoryApp that the starter created.
    current_app is the Flask app that is running right now.
    """

    return current_app.config["STORE"]


def product_to_json(product: Product) -> dict:
    """
    Return a Product as a dictionary, including its code.
    Product.to_dict() does not include the code (it is the key in products.json).
    """

    data = product.to_dict()

    data["code"] = product.code

    return data


def error_response(message: str, status: int):
    """
    Return a clear error as JSON, with a status code.
    """

    return jsonify({"error": message}), status


# ------------------------------------------------------------
# READ (GET)
# ------------------------------------------------------------

@api.get("/health")
def health():
    """
    GET /health
    Check that the app is running.
    """

    return jsonify({"status": "ok"})


@api.get("/products")
def list_products():
    """
    GET /products
    GET /products?category=Accessories
    GET /products?page=2&per_page=5

    List products, one page at a time.
    """

    store = get_store()

    try:

        page, per_page = read_page_settings()

    except ValueError as error:

        return error_response(str(error), 400)

    # Query parameter: None if it is not in the address.
    category = request.args.get("category")

    products = []

    for product in store.data.inventory.values():

        if category is None or product.category.lower() == category.lower():

            products.append(product_to_json(product))

    # Pagination: take only one page of products (slicing, Day 4).
    start = (page - 1) * per_page

    end = start + per_page

    return jsonify({
        "products": products[start:end],
        "page": page,
        "per_page": per_page,
        "total": len(products)
    })


@api.get("/products/<code>")
def view_product(code):
    """
    GET /products/PR102
    View one product. 404 if it does not exist.
    """

    store = get_store()

    try:

        # Reuse the Day 15 method: ValueError if the product does not exist.
        product = store.products.get_product(code)

    except ValueError as error:

        return error_response(str(error), 404)

    return jsonify(product_to_json(product))


# ------------------------------------------------------------
# CREATE (POST)
# ------------------------------------------------------------

@api.post("/products")
def create_product():
    """
    POST /products
    Body: {"code": "PR110", "name": "Tablet", "price": 15000, "stock": 5, "category": "Electronics"}

    Create a new product. 201 if created.
    """

    store = get_store()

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

        return error_response(str(error), 400)

    # STEP 2: A product code must be unique: 409 Conflict if it already exists.
    if store.products.find_product(data["code"]) is not None:

        return error_response("Product code already exists.", 409)

    # STEP 3: Reuse add_product(): it checks empty names, price > 0, and stock >= 0.
    try:

        store.products.add_product(
            data["code"],
            data["name"],
            data["price"],
            data["stock"],
            data.get("category", "General")
        )

    except ValueError as error:

        return error_response(str(error), 400)

    # STEP 4: Save to the files, then return the new product.
    store.storage.save_data()

    product = store.products.get_product(data["code"])

    return jsonify(product_to_json(product)), 201


# ------------------------------------------------------------
# UPDATE (PATCH)
# ------------------------------------------------------------

@api.patch("/products/<code>")
def update_product(code):
    """
    PATCH /products/PR102
    Body: {"price": 550}

    Update only the fields that are sent: name, price, category.
    Stock is NOT allowed here (stock changes only when stock is received).
    """

    store = get_store()

    # STEP 1: The product must exist.
    try:

        product = store.products.get_product(code)

    except ValueError as error:

        return error_response(str(error), 404)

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

        return error_response(str(error), 400)

    # STEP 3: Fields that are not sent keep their current values.
    # Reuse update_product(): it checks the name and the price.
    try:

        store.products.update_product(
            product.code,
            data.get("name", product.name),
            data.get("price", product.price),
            data.get("category", product.category)
        )

    except ValueError as error:

        return error_response(str(error), 400)

    # STEP 4: Save to the files, then return the updated product.
    store.storage.save_data()

    return jsonify(product_to_json(product))
