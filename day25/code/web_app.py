"""
Day 23: PROVIDED FLASK STARTER.

Creates the Flask app and connects our existing store objects (InventoryApp).
Our routes are in api_routes.py (products), contact_routes.py (suppliers, customers),
and order_routes.py (orders and stock receipts).

Run:  python web_app.py
Then open: http://127.0.0.1:5000/health
"""

from pathlib import Path

from flask import Flask

from api_routes import api
from contact_routes import contacts_api
from order_routes import orders_api
from main import InventoryApp
from storage import DATA_FOLDER


def create_app(data_folder: Path = DATA_FOLDER) -> Flask:
    """
    PROVIDED STARTER: create the Flask app and connect our store objects.

    This is called an "app factory": a function that builds the app.
    Tests pass a temporary data_folder, so the real data is never touched.
    """

    app = Flask(__name__)

    # Create our InventoryApp (the same classes as the menu) and load the data.
    # If a data file is damaged, load_data() raises ValueError and the app does not start,
    # so the damaged file is never overwritten.
    store = InventoryApp(data_folder)

    store.storage.load_data()

    # Keep the store inside the app, so every route can use it.
    app.config["STORE"] = store

    # Add our routes (from api_routes.py, contact_routes.py, and order_routes.py).
    app.register_blueprint(api)

    app.register_blueprint(contacts_api)

    app.register_blueprint(orders_api)

    return app


if __name__ == "__main__":

    # Debug mode: helpful error pages, and the server restarts after code changes.
    create_app().run(debug=True)
