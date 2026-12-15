# ============================================================
# EXAMPLE 3: A SMALL JSON API
#
# Learn: return JSON with jsonify, status codes (200, 201, 400, 404),
#        GET to read, POST to create, read a JSON body.
# Run:   python ex3_json_api.py   (use Postman for the POST request)
# ============================================================

from flask import Flask, jsonify, request

app = Flask(__name__)

# Data kept in memory (it is lost when the server stops).
products = {
    "PR101": {"name": "Laptop", "price": 55000},
    "PR102": {"name": "Mouse", "price": 500},
}


# GET: read all products.
@app.get("/products")
def list_products():
    return jsonify(products)


# GET: read one product. 404 if it does not exist.
# Try: /products/PR101   /products/ZZ999
@app.get("/products/<code>")
def view_product(code):
    product = products.get(code)
    if product is None:
        return jsonify({"error": "Product not found."}), 404
    return jsonify(product)


# POST: create a product from a JSON body.
# Postman: POST /products, Body → raw → JSON:
#   {"code": "PR103", "name": "Keyboard", "price": 1200}
@app.post("/products")
def create_product():
    data = request.get_json(silent=True)          # None if the body is not JSON

    if data is None or "code" not in data or "name" not in data or "price" not in data:
        return jsonify({"error": "Send code, name, and price."}), 400

    if data["code"] in products:
        return jsonify({"error": "Product code already exists."}), 409

    products[data["code"]] = {"name": data["name"], "price": data["price"]}
    return jsonify(products[data["code"]]), 201   # 201 = Created


# A custom page for any address that does not exist.
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "This address does not exist."}), 404


if __name__ == "__main__":
    app.run(debug=True)
