"""
Day 23: our store as a web app, with Flask.

Run:  python web_app.py
Then open: http://127.0.0.1:5000/health
"""

from flask import Flask, jsonify, request

from main import InventoryApp


# Create the Flask app.
app = Flask(__name__)

# Create our store (the same classes as the menu) and load the products.
store = InventoryApp()
store.storage.load_data()


def product_to_json(product):
    """
    Turn a Product object into a dictionary, including its code.
    """

    data = product.to_dict()
    data["code"] = product.code
    return data


# GET /health
# Check that the app is running.
@app.get("/health")
def health():
    return jsonify({"status": "ok"})


# GET /products
# GET /products?category=Accessories
# List all products, or only one category.
@app.get("/products")
def list_products():
    category = request.args.get("category")

    products = []
    for product in store.data.inventory.values():
        if category is None or product.category.lower() == category.lower():
            products.append(product_to_json(product))

    return jsonify(products)


# GET /products/PR102
# View one product. 404 if it does not exist.
@app.get("/products/<code>")
def view_product(code):
    product = store.products.find_product(code)

    if product is None:
        return jsonify({"error": "Product not found."}), 404

    return jsonify(product_to_json(product))


# Start the web server.
if __name__ == "__main__":
    app.run(debug=True)
