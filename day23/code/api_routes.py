"""
Day 23: our API routes.

A Blueprint is a group of routes in its own file.
The provided starter (web_app.py) connects it to the app.
"""

from flask import Blueprint, current_app, jsonify, request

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


# ------------------------------------------------------------
# ROUTES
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

    List all products, or only one category.
    """

    store = get_store()

    # Query parameter: None if it is not in the address.
    category = request.args.get("category")

    products = []

    for product in store.data.inventory.values():

        if category is None or product.category.lower() == category.lower():

            products.append(product_to_json(product))

    return jsonify(products)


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

        return jsonify({"error": str(error)}), 404

    return jsonify(product_to_json(product))
