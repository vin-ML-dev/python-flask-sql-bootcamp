# ============================================================
# EXAMPLE 5: A FORM THAT SAVES PRODUCTS IN A JSON FILE
#
# Learn: GET and POST on the same route, read form fields (request.form),
#        show errors, save to a JSON file, and redirect after success.
# File:  templates/add_product.html
# Run:   python ex5_forms.py
# Open:  http://127.0.0.1:5000/add
# ============================================================

import json
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# The JSON file, in the same folder as this Python file.
PRODUCTS_FILE = Path(__file__).parent / "products.json"


def load_products():
    """Read the products from the JSON file. Empty list if the file does not exist."""
    if not PRODUCTS_FILE.exists():
        return []
    with open(PRODUCTS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_products(products):
    """Write the products to the JSON file."""
    with open(PRODUCTS_FILE, "w", encoding="utf-8") as file:
        json.dump(products, file, indent=4)


# GET  /add → show the form and the products
# POST /add → the form was submitted
@app.route("/add", methods=["GET", "POST"])
def add_product():
    products = load_products()
    error = None

    if request.method == "POST":
        # Read the form fields (always text).
        name = request.form.get("name", "").strip()
        price = request.form.get("price", "").strip()

        # Check the values.
        if name == "":
            error = "Product name cannot be empty."
        elif not price.isdigit():          # isdigit(): True if the text has only digits 0-9
            error = "Price must be a whole number, like 500."
        else:
            # Add the product and save the file.
            products.append({"name": name, "price": int(price)})
            save_products(products)

            # Redirect after success, so refreshing the page does not add it again.
            return redirect(url_for("add_product"))

    return render_template("add_product.html", products=products, error=error)


if __name__ == "__main__":
    app.run(debug=True)
