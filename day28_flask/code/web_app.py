"""
Day 23-28: our store as a web app, with Flask.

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

Day 26 changes the online store:
    Every form is a Flask-WTF form (forms.py), with CSRF protection

Day 27 adds:
    Create account, login, and logout for the store operators
    Visitors can only look at products. Everything else needs a login
    CSRF protection for every change, in the API too

Day 28 adds, for logged-in operators:
    Reports: sales, low stock, and stock history
    Filters, and CSV downloads
"""

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFError, CSRFProtect, generate_csrf

from accounts import AccountManager
from api_checks import (
    check_allowed_fields,
    check_number,
    check_required_fields,
    check_text,
    check_whole_number,
    get_json_body,
    read_page_settings
)
from csv_download import csv_download
from form_checks import read_price, read_quantity, read_stock
from forms import AddProductForm, AddToOrderForm, ButtonForm, ContactForm, EditProductForm, LoginForm, ReceiveStockForm, SignupForm
from main import InventoryApp
from report_filters import check_filters, check_limit, read_filters
from secret_key import get_secret_key


# Create the Flask app.
app = Flask(__name__)

# The browser does not send our session cookie with a form from another site.
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Create our store (the same classes as the menu) and load the data.
store = InventoryApp()
store.storage.load_data()

# The accounts that can log in (data/users.json).
accounts = AccountManager()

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
# LOGIN AND PROTECTION (DAY 27)
# ************************************************************

# Visitors who are NOT logged in can only look at these.
# The names are the names of our route functions ("static" is the CSS file).
PUBLIC_ROUTES = ["static", "shop", "product_page", "health", "list_products", "view_product", "csrf_token"]


def is_page():
    """
    True for a store page, False for the JSON API.
    The functions of our store pages have names that end with "_page".
    """

    return request.endpoint is not None and request.endpoint.endswith("_page")


# Flask runs this function BEFORE every request.
# Return nothing: continue to the route. Return a response: stop here.
@app.before_request
def require_login():
    # The operator is logged in.
    if "username" in session:
        if accounts.account_exists(session["username"]):
            return

        # This account does not exist any more. Forget the old session.
        session.clear()

    # Everyone can open and send the login form.
    if request.endpoint == "login_page":
        return

    # Everyone can create the FIRST account. After that, only an operator can.
    if request.endpoint == "signup_page" and not accounts.has_accounts():
        return

    # Visitors can look (GET), but they cannot change anything (POST, PATCH).
    if request.method == "GET" and request.endpoint in PUBLIC_ROUTES:
        return

    # No such address: let Flask answer 404 or 405.
    if request.endpoint is None:
        return

    if is_page():
        return redirect(url_for("login_page"))

    return jsonify({"error": "Please log in first."}), 401


# Check the CSRF token of EVERY POST and PATCH, in the store pages and in the API.
# This line is after require_login, so the login is checked first.
CSRFProtect(app)


# Runs when a CSRF token is missing, wrong, or too old (1 hour).
@app.errorhandler(CSRFError)
def csrf_error(error):
    if is_page():
        return render_template("csrf_error.html", message=error.description), 400

    return jsonify({"error": error.description}), 400


# GET  /login   show the form
# POST /login   check the username and the password
@app.route("/login", methods=["GET", "POST"])
def login_page():
    form = LoginForm()
    error = None

    # No account yet: create the first one.
    if not accounts.has_accounts():
        return redirect(url_for("signup_page"))

    if form.validate_on_submit():
        if accounts.check_login(form.username.data, form.password.data):
            # Start a new session, and remember who is logged in.
            session.clear()
            session["username"] = form.username.data.strip().lower()

            return redirect(url_for("shop"))

        # Do not say WHICH one is wrong. That would help a person who is guessing.
        error = "Wrong username or password."

    return render_template("login.html", form=form, error=error)


# GET  /signup   show the form
# POST /signup   create the account
# require_login() decides who can open this page.
@app.route("/signup", methods=["GET", "POST"])
def signup_page():
    form = SignupForm()
    error = None

    if form.validate_on_submit():
        try:
            username = accounts.create_account(form.username.data, form.password.data)

            # An operator made an account for another person: show the list.
            if "username" in session:
                return redirect(url_for("accounts_page"))

            # The first account: log in now.
            session.clear()
            session["username"] = username

            return redirect(url_for("shop"))
        except ValueError as problem:
            error = str(problem)

    return render_template("signup.html", form=form, error=error)


# GET /accounts
# The usernames only. Never show a password or a hash.
@app.get("/accounts")
def accounts_page():
    return render_template("accounts.html", usernames=sorted(accounts.users))


# POST /logout
# Forget who is logged in. It is a change, so it uses POST.
@app.post("/logout")
def logout_page():
    session.clear()

    return redirect(url_for("shop"))


# GET /csrf-token
# For Postman: a page has the token in its form, but Postman must ask for it.
@app.get("/csrf-token")
def csrf_token():
    return jsonify({"csrf_token": generate_csrf()})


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

    form = AddToOrderForm()
    error = None

    # Items can only be added to draft orders, so the list shows only those.
    # Each choice is (value that is sent, text that is shown). The newest comes first.
    form.order_id.choices = []
    for order in reversed(store.data.draft_orders):
        if order.status == "Draft":
            form.order_id.choices.append((order.order_id, order.order_id))
    form.order_id.choices.append(("", "New order"))

    # True only for a POST with a good CSRF token and good values.
    if form.validate_on_submit():
        try:
            if form.order_id.data == "":
                order = store.drafts.create_draft_order()
            else:
                order = store.drafts.get_draft_order(form.order_id.data)

            # The form sends no price. add_item_to_draft() copies it from the catalog.
            store.drafts.add_item_to_draft(order, product.code, read_quantity(form.quantity.data))
            store.storage.save_data()

            return redirect(url_for("order_page", order_id=order.order_id))
        except ValueError as problem:
            error = str(problem)

    return render_template("product.html", product=product, form=form, error=error)


# GET  /add-product   show the empty form
# POST /add-product   the form was submitted
@app.route("/add-product", methods=["GET", "POST"])
def add_product_page():
    form = AddProductForm()
    error = None

    # True only for a POST with a good CSRF token and good values.
    if form.validate_on_submit():
        try:
            # The same add_product() as the menu and the API.
            store.products.add_product(
                form.code.data,
                form.name.data,
                read_price(form.price.data),
                read_stock(form.stock.data),
                form.category.data
            )
            store.storage.save_data()

            # Go to the new product's page.
            return redirect(url_for("product_page", code=form.code.data.strip().upper()))
        except ValueError as problem:
            error = str(problem)

    # The form remembers what the user typed, and the errors.
    return render_template("add_product.html", form=form, error=error)


# GET  /edit-product/PR102   show the form with the current values
# POST /edit-product/PR102   the form was submitted
# Stock is not in this form (the same rule as PATCH /products/<code>).
@app.route("/edit-product/<code>", methods=["GET", "POST"])
def edit_product_page(code):
    product = store.products.find_product(code)

    if product is None:
        return render_template("not_found.html", code=code), 404

    # obj=product: start with the product's own name, price, and category.
    form = EditProductForm(obj=product)
    error = None

    if form.validate_on_submit():
        try:
            # The same update_product() as the menu and the API.
            store.products.update_product(
                product.code,
                form.name.data,
                read_price(form.price.data),
                form.category.data.strip() or "General"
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
    form = ContactForm()
    error = None

    if form.validate_on_submit():
        try:
            store.suppliers.add_contact(
                form.code.data,
                form.name.data,
                form.phone.data,
                form.email.data
            )
            store.storage.save_data()

            return redirect(url_for("contacts_page"))
        except ValueError as problem:
            error = str(problem)

    return render_template("add_contact.html", kind="Supplier", form=form, error=error)


# GET and POST /add-customer
# ADAPTED: copied from /add-supplier, with "supplier" changed to "customer".
@app.route("/add-customer", methods=["GET", "POST"])
def add_customer_page():
    form = ContactForm()
    error = None

    if form.validate_on_submit():
        try:
            store.customers.add_contact(
                form.code.data,
                form.name.data,
                form.phone.data,
                form.email.data
            )
            store.storage.save_data()

            return redirect(url_for("contacts_page"))
        except ValueError as problem:
            error = str(problem)

    return render_template("add_contact.html", kind="Customer", form=form, error=error)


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
    # ?code=PR102 in the address selects that product.
    form = ReceiveStockForm(code=request.args.get("code", ""))
    error = None

    # Each choice is (value that is sent, text that is shown).
    form.code.choices = []
    for product in store.data.inventory.values():
        form.code.choices.append((product.code, f"{product.name} ({product.stock} in stock)"))

    if form.validate_on_submit():
        try:
            # The same add_stock() as the menu and the API.
            store.products.add_stock(form.code.data, read_quantity(form.quantity.data))
            store.storage.save_data()

            return redirect(url_for("product_page", code=form.code.data))
        except ValueError as problem:
            error = str(problem)

    return render_template("receive_stock.html", form=form, error=error)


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

    return render_template("order.html", order=order, form=ButtonForm(), error=None)


# POST /order-list/D1001/confirm
# The "Confirm order" button.
@app.post("/order-list/<order_id>/confirm")
def confirm_order_page(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return render_template("order_not_found.html", order_id=order_id), 404

    form = ButtonForm()
    error = None

    # False if the CSRF token is missing or wrong. Then nothing changes.
    if form.validate_on_submit():
        try:
            # Checks the status and ALL the stock first. If anything is wrong, nothing changes.
            store.drafts.confirm_order(order)
            store.storage.save_data()

            return redirect(url_for("order_page", order_id=order.order_id))
        except ValueError as problem:
            error = str(problem)

    return render_template("order.html", order=order, form=form, error=error)


# GET  /order-list/D1001/cancel   ask "Are you sure?" (nothing changes yet)
# POST /order-list/D1001/cancel   the "Yes, cancel" button
@app.route("/order-list/<order_id>/cancel", methods=["GET", "POST"])
def cancel_order_page(order_id):
    order = store.drafts.find_draft_order(order_id)

    if order is None:
        return render_template("order_not_found.html", order_id=order_id), 404

    form = ButtonForm()
    error = None

    # False for a GET, and for a POST without a good CSRF token. Then nothing changes.
    if form.validate_on_submit():
        try:
            # Rejects an order that is already cancelled, so stock is given back only once.
            store.drafts.cancel_order(order)
            store.storage.save_data()

            return redirect(url_for("order_page", order_id=order.order_id))
        except ValueError as problem:
            error = str(problem)

    return render_template("cancel_order.html", order=order, form=form, error=error)


# ------------------------------------------------------------
# REPORTS (DAY 28)
#
# Every name ends with "_page" and is NOT in PUBLIC_ROUTES,
# so require_login() protects the reports and the downloads.
# Reports only READ, so they all use GET.
# ------------------------------------------------------------

# GET /sales-report
# GET /sales-report?from_date=2026-12-01&to_date=2026-12-24&product=PR102
@app.get("/sales-report")
def sales_report_page():
    filters = read_filters()
    products = store.data.inventory.values()

    try:
        check_filters(filters, store.data.inventory)
    except ValueError as problem:
        return render_template("sales_report.html", filters=filters, products=products, error=str(problem)), 400

    rows = store.store_reports.sales(filters)
    totals = store.store_reports.sales_totals(rows)

    return render_template("sales_report.html", filters=filters, products=products, rows=rows, totals=totals)


# GET /sales-report/download
# The same filters and the same rows as the page.
@app.get("/sales-report/download")
def sales_download_page():
    filters = read_filters()

    try:
        check_filters(filters, store.data.inventory)
    except ValueError:
        # The report page shows the error.
        return redirect(url_for("sales_report_page", **filters))

    rows = store.store_reports.sales(filters)

    return csv_download(rows, ["date", "order_id", "code", "product", "quantity", "total"], "sales.csv")


# GET /low-stock
# GET /low-stock?limit=20
@app.get("/low-stock")
def low_stock_page():
    limit = request.args.get("limit", "10")

    try:
        rows = store.store_reports.low_stock(check_limit(limit))
    except ValueError as problem:
        return render_template("low_stock.html", limit=limit, error=str(problem)), 400

    return render_template("low_stock.html", limit=limit, rows=rows)


# GET /low-stock/download
@app.get("/low-stock/download")
def low_stock_download_page():
    limit = request.args.get("limit", "10")

    try:
        rows = store.store_reports.low_stock(check_limit(limit))
    except ValueError:
        return redirect(url_for("low_stock_page", limit=limit))

    return csv_download(rows, ["code", "product", "category", "stock"], "low_stock.csv")


# GET /stock-history
@app.get("/stock-history")
def stock_history_page():
    filters = read_filters()
    products = store.data.inventory.values()

    try:
        check_filters(filters, store.data.inventory)
    except ValueError as problem:
        return render_template("stock_history.html", filters=filters, products=products, error=str(problem)), 400

    rows = store.store_reports.stock_history(filters)

    return render_template("stock_history.html", filters=filters, products=products, rows=rows)


# GET /stock-history/download
@app.get("/stock-history/download")
def stock_history_download_page():
    filters = read_filters()

    try:
        check_filters(filters, store.data.inventory)
    except ValueError:
        return redirect(url_for("stock_history_page", **filters))

    rows = store.store_reports.stock_history(filters)

    return csv_download(rows, ["date", "code", "product", "change", "stock_after", "reason"], "stock_history.csv")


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
    # The key is NOT in the code. It is in the .env file.
    app.config["SECRET_KEY"] = get_secret_key()

    app.run(debug=True)
