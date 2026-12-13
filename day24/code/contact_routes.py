"""
Day 24: supplier and customer routes.

PROVIDED: the supplier routes.
ADAPTED:  the customer routes, made by copying the supplier routes
          and changing "supplier" to "customer".
"""

from flask import Blueprint, jsonify

from api_checks import (
    check_allowed_fields,
    check_required_fields,
    check_text,
    get_json_body
)
from api_routes import error_response, get_store
from contacts import Contact


contacts_api = Blueprint("contacts_api", __name__)


def contact_to_json(contact: Contact) -> dict:
    """
    Return a Contact as a dictionary, including its code.
    """

    data = contact.to_dict()

    data["code"] = contact.code

    return data


def check_contact_body(data: dict) -> None:
    """
    Check the JSON body for a new supplier or customer.
    """

    check_allowed_fields(data, ["code", "name", "phone", "email"])

    check_required_fields(data, ["code", "name", "phone"])

    for field in ["code", "name", "phone", "email"]:

        check_text(data, field)


# ------------------------------------------------------------
# SUPPLIERS (PROVIDED)
# ------------------------------------------------------------

@contacts_api.get("/suppliers")
def list_suppliers():
    """
    GET /suppliers
    """

    store = get_store()

    suppliers = []

    for supplier in store.data.suppliers.values():

        suppliers.append(contact_to_json(supplier))

    return jsonify(suppliers)


@contacts_api.get("/suppliers/<code>")
def view_supplier(code):
    """
    GET /suppliers/SUP01
    """

    store = get_store()

    try:

        supplier = store.suppliers.get_contact(code)

    except ValueError as error:

        return error_response(str(error), 404)

    return jsonify(contact_to_json(supplier))


@contacts_api.post("/suppliers")
def create_supplier():
    """
    POST /suppliers
    Body: {"code": "SUP03", "name": "Cable Mart", "phone": "9988776655"}
    """

    store = get_store()

    try:

        data = get_json_body()

        check_contact_body(data)

    except ValueError as error:

        return error_response(str(error), 400)

    if store.suppliers.find_contact(data["code"]) is not None:

        return error_response("Supplier code already exists.", 409)

    try:

        supplier = store.suppliers.add_contact(
            data["code"],
            data["name"],
            data["phone"],
            data.get("email", "")
        )

    except ValueError as error:

        return error_response(str(error), 400)

    store.storage.save_data()

    return jsonify(contact_to_json(supplier)), 201


# ------------------------------------------------------------
# CUSTOMERS (ADAPTED FROM THE SUPPLIER ROUTES)
# ------------------------------------------------------------

@contacts_api.get("/customers")
def list_customers():
    """
    GET /customers
    """

    store = get_store()

    customers = []

    for customer in store.data.customers.values():

        customers.append(contact_to_json(customer))

    return jsonify(customers)


@contacts_api.get("/customers/<code>")
def view_customer(code):
    """
    GET /customers/CUS01
    """

    store = get_store()

    try:

        customer = store.customers.get_contact(code)

    except ValueError as error:

        return error_response(str(error), 404)

    return jsonify(contact_to_json(customer))


@contacts_api.post("/customers")
def create_customer():
    """
    POST /customers
    Body: {"code": "CUS03", "name": "Neha Singh", "phone": "9000033333"}
    """

    store = get_store()

    try:

        data = get_json_body()

        check_contact_body(data)

    except ValueError as error:

        return error_response(str(error), 400)

    if store.customers.find_contact(data["code"]) is not None:

        return error_response("Customer code already exists.", 409)

    try:

        customer = store.customers.add_contact(
            data["code"],
            data["name"],
            data["phone"],
            data.get("email", "")
        )

    except ValueError as error:

        return error_response(str(error), 400)

    store.storage.save_data()

    return jsonify(contact_to_json(customer)), 201
