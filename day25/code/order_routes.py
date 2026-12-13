"""
Day 25: order routes.

PROVIDED: create, list, and view orders; add items.
COMPLETED TODAY: receive stock, confirm, and cancel.

An order moves through these statuses:
    Draft  --confirm-->  Confirmed  --cancel-->  Cancelled
    Draft  --cancel--->  Cancelled

GET requests only READ. Every change uses POST.
"""

from flask import Blueprint, jsonify

from api_checks import (
    check_allowed_fields,
    check_required_fields,
    check_text,
    check_whole_number,
    get_json_body
)
from api_routes import error_response, get_store, product_to_json


orders_api = Blueprint("orders_api", __name__)


# ------------------------------------------------------------
# HELPER
# ------------------------------------------------------------

def find_order_or_404(order_id: str):
    """
    Return (order, None) if the order exists,
    or (None, a 404 error response) if it does not.
    """

    store = get_store()

    try:

        return store.drafts.get_draft_order(order_id), None

    except ValueError as error:

        return None, error_response(str(error), 404)


# ------------------------------------------------------------
# STOCK RECEIPTS
# ------------------------------------------------------------

@orders_api.post("/stock-receipts")
def receive_stock():
    """
    POST /stock-receipts
    Body: {"code": "PR101", "quantity": 5}

    Record stock that has arrived at the store.
    """

    store = get_store()

    try:

        data = get_json_body()

        check_allowed_fields(data, ["code", "quantity"])

        check_required_fields(data, ["code", "quantity"])

        check_text(data, "code")

        check_whole_number(data, "quantity")

    except ValueError as error:

        return error_response(str(error), 400)

    try:

        product = store.products.get_product(data["code"])

    except ValueError as error:

        return error_response(str(error), 404)

    try:

        # Reuse the Day 15 method: it checks the quantity is more than 0.
        store.products.add_stock(product.code, data["quantity"])

    except ValueError as error:

        return error_response(str(error), 400)

    store.storage.save_data()

    return jsonify({
        "received": data["quantity"],
        "product": product_to_json(product)
    })


# ------------------------------------------------------------
# ORDERS: CREATE, LIST, VIEW (PROVIDED)
# ------------------------------------------------------------

@orders_api.post("/orders")
def create_order():
    """
    POST /orders
    Create a new, empty draft order.
    """

    store = get_store()

    order = store.drafts.create_draft_order()

    store.storage.save_data()

    return jsonify(order.to_dict()), 201


@orders_api.get("/orders")
def list_orders():
    """
    GET /orders
    """

    store = get_store()

    orders = []

    for order in store.data.draft_orders:

        orders.append(order.to_dict())

    return jsonify(orders)


@orders_api.get("/orders/<order_id>")
def view_order(order_id):
    """
    GET /orders/D1001
    """

    order, error = find_order_or_404(order_id)

    if error:

        return error

    return jsonify(order.to_dict())


# ------------------------------------------------------------
# ORDER ITEMS (PROVIDED)
# ------------------------------------------------------------

@orders_api.post("/orders/<order_id>/items")
def add_order_item(order_id):
    """
    POST /orders/D1001/items
    Body: {"code": "PR102", "quantity": 2}

    The price is NOT sent by the client.
    It is read from the server's catalog.
    """

    store = get_store()

    order, error = find_order_or_404(order_id)

    if error:

        return error

    if order.status != "Draft":

        return error_response("Items can only be added to draft orders.", 409)

    # "price" is not an allowed field: the client cannot choose the price.
    try:

        data = get_json_body()

        check_allowed_fields(data, ["code", "quantity"])

        check_required_fields(data, ["code", "quantity"])

        check_text(data, "code")

        check_whole_number(data, "quantity")

    except ValueError as error:

        return error_response(str(error), 400)

    try:

        store.products.get_product(data["code"])

    except ValueError as error:

        return error_response(str(error), 404)

    try:

        # Reuse the Day 13-15 method: OrderItem checks the quantity
        # and copies the price from the catalog.
        item = store.drafts.add_item_to_draft(order, data["code"], data["quantity"])

    except ValueError as error:

        return error_response(str(error), 400)

    store.storage.save_data()

    return jsonify({
        "item": item.to_dict(),
        "order": order.to_dict()
    }), 201


# ------------------------------------------------------------
# CONFIRM AND CANCEL (COMPLETED TODAY)
# ------------------------------------------------------------

@orders_api.post("/orders/<order_id>/confirm")
def confirm_order(order_id):
    """
    POST /orders/D1001/confirm
    Reduce the stock and change the status to Confirmed.
    """

    store = get_store()

    order, error = find_order_or_404(order_id)

    if error:

        return error

    # Repeated action: an order can only be confirmed once.
    if order.status != "Draft":

        return error_response("Only draft orders can be confirmed.", 409)

    try:

        # Check first, change later: if one product does not have enough stock,
        # NO stock is changed.
        store.drafts.confirm_order(order)

    except ValueError as error:

        return error_response(str(error), 400)

    store.storage.save_data()

    return jsonify(order.to_dict())


@orders_api.post("/orders/<order_id>/cancel")
def cancel_order(order_id):
    """
    POST /orders/D1001/cancel
    Give the stock back (if confirmed) and change the status to Cancelled.
    """

    store = get_store()

    order, error = find_order_or_404(order_id)

    if error:

        return error

    # Repeated action: an order can only be cancelled once,
    # so the stock is never given back twice.
    if order.status == "Cancelled":

        return error_response("Order is already cancelled.", 409)

    try:

        store.drafts.cancel_order(order)

    except ValueError as error:

        return error_response(str(error), 400)

    store.storage.save_data()

    return jsonify(order.to_dict())
