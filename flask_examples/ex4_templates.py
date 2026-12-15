# ============================================================
# EXAMPLE 4: HTML PAGES WITH TEMPLATES
#
# Learn: render_template, Jinja {{ variables }}, {% for %} loops,
#        {% if %} conditions, and url_for for links.
# Files: templates/product_list.html, templates/product_detail.html
# Run:   python ex4_templates.py
# Open:  http://127.0.0.1:5000/products
# ============================================================

from flask import Flask, render_template

app = Flask(__name__)

products = [
    {"code": "PR101", "name": "Laptop", "price": 55000, "stock": 10},
    {"code": "PR102", "name": "Mouse", "price": 500, "stock": 0},
    {"code": "PR103", "name": "Keyboard", "price": 1200, "stock": 30},
]


@app.route("/products")
def product_list():
    # Send Python data to the HTML template.
    return render_template("product_list.html", store_name="Our Store", products=products)


@app.route("/products/<code>")
def product_detail(code):
    for product in products:
        if product["code"] == code:
            return render_template("product_detail.html", product=product)
    return "Product not found.", 404


if __name__ == "__main__":
    app.run(debug=True)
