"""
Day 23-25: our store as a web app, with Flask.

Run:  python web_app.py
Then open: http://127.0.0.1:5000

The app has two parts, and both use the same store and the same data:
    PART 1: the online store   (HTML pages, for people, in a browser)
    PART 2: the JSON API       (JSON data, for programs, in Postman)

Day 24 adds to the API:
    POST  /products           create a product
    PATCH /products/<code>    update a product
    GET   /products?page=2    pages of products
    Suppliers and customers

Day 25 adds, to the API and to the online store:
    Receive stock
    Create an order and add items (the price comes from the catalog)
    Confirm an order: reduce stock
    Cancel an order: give stock back
"""

from flask import Flask, jsonify, redirect, render_template, request, url_for

from api_checks import (
    check_allowed_fields,
    check_number,
    check_required_fields,
    check_text,
    check_whole_number,
    get_json_body,
    read_page_settings
)
from form_checks import read_price, read_quantity, read_stock
from main import InventoryApp


# Create the Flask app.
app = Flask(__name__)

# Create our store (the same classes as the menu) and load the data.
store = InventoryApp()
store.storage.load_data()

# How many products to show on one page of the online store.
PRODUCTS_PER_PAGE = 3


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


# ************************************************************
# PART 1: THE ONLINE STORE (HTML PAGES)
#
# These routes return pages made from the templates folder.
# ************************************************************

# GET /
# GET /?category=Accessories
# GET /?page=2
# The shop: product cards, one page at a time.
@app.get("/")
def shop():
    category = request.args.get("category")
    page = request.args.get("page", 1, type=int)

    if page < 1:
        page = 1

    # Collect the category names for the filter links (a set has no duplicates).
    categories = set()
    products = []

    for product in store.data.inventory.values():
        categories.add(product.category)
        if category is None or product.category.lower() == category.lower():
            products.append(product)

    # Take only one page of products (slicing, Day 4).
    start = (page - 1) * PRODUCTS_PER_PAGE
    end = start + PRODUCTS_PER_PAGE

    return render_template(
        "shop.html",
        products=products[start:end],
        categories=sorted(categories),
        category=category,
        page=page,
        has_next=end < len(products)
    )


# GET  /shop/PR102   the page of one product (404 page if it does not exist)
# POST /shop/PR102   the "Add to order" form was submitted (Day 25)
@app.route("/shop/<code>", methods=["GET", "POST"])
def product_page(code):
    product = store.products.find_product(code)

    if product is None:
        return render_template("not_found.html", code=code), 404

    error = None

    if request.method == "POST":
        try:
            # Check the quantity first, so a wrong value does not leave an empty order.
            quantity = read_quantity(request.form.get("quantity", ""))
            order_id = request.form.get("order_id", "")

            if order_id == "":
                order = store.drafts.create_draft_order()
            else:
                order = store.drafts.get_draft_order(order_id)

            # The form sends no price. add_item_to_draft() copies it from the catalog.
            store.drafts.add_item_to_draft(order, product.code, quantity)
            store.storage.save_data()

            return redirect(url_for("order_page", order_id=order.order_id))
        except ValueError as problem:
            error = str(problem)

    # Items can only be added to draft orders, so the form lists only those.
    drafts = []
    for order in store.data.draft_orders:
        if order.status == "Draft":
            drafts.append(order)

    return render_template("product.html", product=product, drafts=drafts, error=error)


# GET  /add-product   show the empty form
# POST /add-product   the form was submitted
@app.route("/add-product", methods=["GET", "POST"])
def add_product_page():
    error = None

    if request.method == "POST":
        try:
            # The same add_product() as the menu and the API.
            store.products.add_product(
                request.form.get("code", ""),
                request.form.get("name", ""),
                read_price(request.form.get("price", "")),
                read_stock(request.form.get("stock", "")),
                request.form.get("category", "")
            )
            store.storage.save_data()

            # Go to the new product's page.
            return redirect(url_for("product_page", code=request.form["code"].strip().upper()))
        except ValueError as problem:
            error = str(problem)

    # request.form keeps what the user typed, so they do not type it again.
    return render_template("add_product.html", form=request.form, error=error)


# GET  /edit-product/PR102   show the form with the current values
# POST /edit-product/PR102   the form was submitted
# Stock is not in this form (the same rule as PATCH /products/<code>).
@app.route("/edit-product/<code>", methods=["GET", "POST"])
def edit_product_page(code):
    product = store.products.find_product(code)

    if product is None:
        return render_template("not_found.html", code=code), 404

    error = None
    form = {"name": product.name, "price": product.price, "category": product.category}

    if request.method == "POST":
        form = request.form
        try:
            # The same update_product() as the menu and the API.
            store.products.update_product(
                product.code,
                form.get("name", ""),
                read_price(form.get("price", "")),
                form.get("category", "").strip() or "General"
            )
            store.storage.save_data()

            return redirect(url_for("product_page", code=product.code))
        except ValueError as problem:
            error = str(problem)

    return render_template("edit_product.html", product=product, form=form, error=error)


# GET /contacts
# Suppliers and customers on one page.
@app.get("/contacts")
def contacts_page():
    return render_template(
        "contacts.html",
        suppliers=store.data.suppliers.values(),
        customers=store.data.customers.values()
    )


# GET and POST /add-supplier
@app.route("/add-supplier", methods=["GET", "POST"])
def add_supplier_page():
    error = None

    if request.method == "POST":
        try:
            store.suppliers.add_contact(
                request.form.get("code", ""),
                request.form.get("name", ""),
                request.form.get("phone", ""),
                request.form.get("email", "")
            )
            store.storage.save_data()

            return redirect(url_for("contacts_page"))
        except ValueError as problem:
            error = str(problem)

    return render_template("add_contact.html", kind="Supplier", form=request.form, error=error)


# GET and POST /add-customer
# ADAPTED: copied from /add-supplier, with "supplier" changed to "customer".
@app.route("/add-customer", methods=["GET", "POST"])
def add_customer_page():
    error = None

    if request.method == "POST":
        try:
            store.customers.add_contact(
                request.form.get("code", ""),
                request.form.get("name", ""),
                request.form.get("phone", ""),
                request.form.get("email", "")
            )
            store.storage.save_data()

            return redirect(url_for("contacts_page"))
        except ValueError as problem:
            error = str(problem)

    return render_template("add_contact.html", kind="Customer", form=request.form, error=error)


# ------------------------------------------------------------
# ORDER PAGES (DAY 25)
#
# GET only SHOWS pages. Every change uses POST.
# ------------------------------------------------------------

# GET  /receive-stock              show the form
# GET  /receive-stock?code=PR102   show the form with this product selected
# POST /receive-stock              the form was submitted
@app.route("/receive-stock", methods=["GET", "POST"])
def receive_stock_page():
    code = request.args.get("code", "")
    error = None

    if request.method == "POST":
        code = request.form.get("code", "")
        try:
            # The same add_stock() as the menu and the API.
            store.products.add_stock(code, read_quantity(request.form.get("quantity", "")))
            store.storage.save_data()

            return redirect(url_for("product_page", code=code))
        except ValueError as problem:
            error = str(problem)

    return render_template(
        "receive_stock.html",
        products=store.data.inventory.values(),
        code=code,
        error=error
    )


# GET /order-list
# All orders.
@app.get("/order-list")
def order_list_page():
    return render_template("order_list.html", orders=store.data.draft_orders)


# GET /order-list/D1001
# One order, with its items and total.
@app.get("/order-list/<order_id>")
def order_page(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return render_template("order_not_found.html", order_id=order_id), 404

    return render_template("order.html", order=order, error=None)


# POST /order-list/D1001/confirm
# The "Confirm order" button.
@app.post("/order-list/<order_id>/confirm")
def confirm_order_page(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return render_template("order_not_found.html", order_id=order_id), 404

    try:
        # Checks the status and ALL the stock first. If anything is wrong, nothing changes.
        store.drafts.confirm_order(order)
    except ValueError as problem:
        return render_template("order.html", order=order, error=str(problem))

    store.storage.save_data()

    return redirect(url_for("order_page", order_id=order.order_id))


# GET  /order-list/D1001/cancel   ask "Are you sure?" (nothing changes yet)
# POST /order-list/D1001/cancel   the "Yes, cancel" button
@app.route("/order-list/<order_id>/cancel", methods=["GET", "POST"])
def cancel_order_page(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return render_template("order_not_found.html", order_id=order_id), 404

    if request.method == "GET":
        return render_template("cancel_order.html", order=order)

    try:
        # Rejects an order that is already cancelled, so stock is given back only once.
        store.drafts.cancel_order(order)
    except ValueError as problem:
        return render_template("order.html", order=order, error=str(problem))

    store.storage.save_data()

    return redirect(url_for("order_page", order_id=order.order_id))


# ************************************************************
# PART 2: THE JSON API (DAYS 23-25)
#
# These routes return JSON. Test them with Postman.
# ************************************************************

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


# ============================================================
# STOCK RECEIPTS (DAY 25)
# ============================================================

# POST /stock-receipts
# Body: {"code": "PR101", "quantity": 5}
# Record stock that has arrived at the store.
@app.post("/stock-receipts")
def receive_stock():
    try:
        data = get_json_body()
        check_allowed_fields(data, ["code", "quantity"])
        check_required_fields(data, ["code", "quantity"])
        check_text(data, "code")
        check_whole_number(data, "quantity")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    product = store.products.find_product(data["code"])

    if product is None:
        return jsonify({"error": "Product not found."}), 404

    # add_stock() checks the quantity is more than 0.
    try:
        store.products.add_stock(product.code, data["quantity"])
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    store.storage.save_data()

    return jsonify({"received": data["quantity"], "product": product_to_json(product)})


# ============================================================
# ORDERS (DAY 25)
#
# An order moves through these statuses:
#     Draft  --confirm-->  Confirmed  --cancel-->  Cancelled
#     Draft  --cancel--->  Cancelled
#
# GET only READS. Every change uses POST.
# ============================================================

# POST /orders
# Create a new, empty draft order.
@app.post("/orders")
def create_order():
    order = store.drafts.create_draft_order()

    store.storage.save_data()

    return jsonify(order.to_dict()), 201


# GET /orders
@app.get("/orders")
def list_orders():
    orders = []
    for order in store.data.draft_orders:
        orders.append(order.to_dict())

    return jsonify(orders)


# GET /orders/D1001
@app.get("/orders/<order_id>")
def view_order(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return jsonify({"error": "Order not found."}), 404

    return jsonify(order.to_dict())


# POST /orders/D1001/items
# Body: {"code": "PR102", "quantity": 2}
# The client does NOT send a price. The price comes from the catalog.
@app.post("/orders/<order_id>/items")
def add_order_item(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return jsonify({"error": "Order not found."}), 404

    if order.status != "Draft":
        return jsonify({"error": "Items can only be added to draft orders."}), 409

    # "price" is not an allowed field: the client cannot choose the price.
    try:
        data = get_json_body()
        check_allowed_fields(data, ["code", "quantity"])
        check_required_fields(data, ["code", "quantity"])
        check_text(data, "code")
        check_whole_number(data, "quantity")
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if store.products.find_product(data["code"]) is None:
        return jsonify({"error": "Product not found."}), 404

    # add_item_to_draft() checks the quantity and copies the price from the catalog.
    try:
        item = store.drafts.add_item_to_draft(order, data["code"], data["quantity"])
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    store.storage.save_data()

    return jsonify({"item": item.to_dict(), "order": order.to_dict()}), 201


# POST /orders/D1001/confirm
# Reduce the stock and change the status to Confirmed.
@app.post("/orders/<order_id>/confirm")
def confirm_order(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return jsonify({"error": "Order not found."}), 404

    # Repeated action: an order can only be confirmed once.
    if order.status != "Draft":
        return jsonify({"error": "Only draft orders can be confirmed."}), 409

    # Check first, change later: if one product does not have enough stock,
    # NO stock is changed.
    try:
        store.drafts.confirm_order(order)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    store.storage.save_data()

    return jsonify(order.to_dict())


# POST /orders/D1001/cancel
# Give the stock back (if confirmed) and change the status to Cancelled.
@app.post("/orders/<order_id>/cancel")
def cancel_order(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return jsonify({"error": "Order not found."}), 404

    # Repeated action: an order can only be cancelled once,
    # so the stock is never given back twice.
    if order.status == "Cancelled":
        return jsonify({"error": "Order is already cancelled."}), 409

    try:
        store.drafts.cancel_order(order)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    store.storage.save_data()

    return jsonify(order.to_dict())


# Start the web server.
if __name__ == "__main__":
    app.run(debug=True)
