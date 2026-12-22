"""
Day 24: tests for the supplier and customer routes.

The temporary data folder has no suppliers.json or customers.json,
so both start empty.
"""


def test_create_and_view_supplier(client):
    response = client.post("/suppliers", json={"code": "sup03", "name": "Cable Mart", "phone": "9988776655"})

    assert response.status_code == 201
    assert response.get_json()["code"] == "SUP03"

    assert client.get("/suppliers/SUP03").status_code == 200
    assert len(client.get("/suppliers").get_json()) == 1


def test_duplicate_supplier(client):
    supplier = {"code": "SUP03", "name": "Cable Mart", "phone": "9988776655"}

    client.post("/suppliers", json=supplier)

    response = client.post("/suppliers", json=supplier)

    assert response.status_code == 409


def test_create_and_view_customer(client):
    response = client.post("/customers", json={"code": "CUS03", "name": "Neha Singh", "phone": "9000033333"})

    assert response.status_code == 201
    assert client.get("/customers/CUS03").get_json()["name"] == "Neha Singh"


def test_customer_missing_phone(client):
    response = client.post("/customers", json={"code": "CUS04", "name": "Amit"})

    assert response.status_code == 400
    assert response.get_json() == {"error": "Missing field: phone"}


def test_missing_customer(client):
    response = client.get("/customers/ZZ999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "Customer not found."}
