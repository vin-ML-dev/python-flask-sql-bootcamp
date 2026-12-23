"""JSON persistence: objects in memory, dictionaries on disk."""

import json
from pathlib import Path
from data import StoreData
from products import Product
from orders import Order
from draft_orders import DraftOrder
from contacts import Contact
from stock_history import StockChange

PROJECT_FOLDER = Path(__file__).parent
DATA_FOLDER = PROJECT_FOLDER / "data"
PRODUCTS_FILE = DATA_FOLDER / "products.json"
ORDERS_FILE = DATA_FOLDER / "orders.json"
DRAFTS_FILE = DATA_FOLDER / "draft_orders.json"


class Storage:
    def __init__(self, data: StoreData, data_folder: Path = DATA_FOLDER):
        self.data = data
        self.data_folder = Path(data_folder)
        self.products_file = self.data_folder / "products.json"
        self.orders_file = self.data_folder / "orders.json"
        self.drafts_file = self.data_folder / "draft_orders.json"
        self.suppliers_file = self.data_folder / "suppliers.json"
        self.customers_file = self.data_folder / "customers.json"
        self.stock_history_file = self.data_folder / "stock_history.json"

    @staticmethod
    def read_json_file(path: Path, empty_value):
        """
        Read data from a JSON file.

        Missing file: return empty_value.
        Damaged file: raise ValueError, so the file is not overwritten.
        """

        # The file does not exist yet.
        if not path.exists():

            print(f"{path.name} not found. Starting with empty data.")

            return empty_value

        try:

            # "with" closes the file automatically.
            with open(path, "r", encoding="utf-8") as file:

                return json.load(file)

        except json.JSONDecodeError:

            # The file exists, but it is not valid JSON.
            raise ValueError(
                f"{path.name} contains invalid data. Please fix or restore it."
            )

    @staticmethod
    def write_json_file(path: Path, data) -> None:
        """
        Save data to a JSON file safely.
        """

        # Create the data folder if it does not exist.
        path.parent.mkdir(exist_ok=True)

        # STEP 1: Write to a temporary file first.
        temp_path = path.with_suffix(".tmp")

        with open(temp_path, "w", encoding="utf-8") as file:

            json.dump(data, file, indent=4)

        # STEP 2: Replace the real file only after writing finished.
        temp_path.replace(path)

    def load_data(self) -> None:
        # Read and convert everything before changing the shared data.
        products = self.read_json_file(self.products_file, {})
        orders = self.read_json_file(self.orders_file, [])
        drafts = self.read_json_file(self.drafts_file, [])
        suppliers = self.read_json_file(self.suppliers_file, {})
        customers = self.read_json_file(self.customers_file, {})
        history = self.read_json_file(self.stock_history_file, [])
        try:
            product_objects = {code: Product.from_dict(code, row) for code, row in products.items()}
            order_objects = [Order.from_dict(row) for row in orders]
            draft_objects = [DraftOrder.from_dict(row) for row in drafts]
            supplier_objects = {code: Contact.from_dict(code, row) for code, row in suppliers.items()}
            customer_objects = {code: Contact.from_dict(code, row) for code, row in customers.items()}
            history_objects = [StockChange.from_dict(row) for row in history]
        except (AttributeError, KeyError, TypeError, ValueError, ArithmeticError) as error:
            raise ValueError(f"Saved data has invalid records. Please fix or restore it: {error}") from error
        self.data.inventory.clear()
        self.data.inventory.update(product_objects)
        self.data.order_history.clear()
        self.data.order_history.extend(order_objects)
        self.data.draft_orders.clear()
        self.data.draft_orders.extend(draft_objects)
        self.data.suppliers.clear()
        self.data.suppliers.update(supplier_objects)
        self.data.customers.clear()
        self.data.customers.update(customer_objects)
        self.data.stock_history.clear()
        self.data.stock_history.extend(history_objects)

        # Day 28: a product from before Day 28 has no history yet.
        # Start its history with the stock it has now.
        codes_with_history = {change.code for change in history_objects}
        for product in self.data.inventory.values():
            if product.code not in codes_with_history:
                self.data.record_stock_change(product, product.stock, "Opening stock")

    def save_data(self) -> None:
        self.write_json_file(self.products_file, {code: product.to_dict() for code, product in self.data.inventory.items()})
        self.write_json_file(self.orders_file, [order.to_dict() for order in self.data.order_history])
        self.write_json_file(self.drafts_file, [order.to_dict() for order in self.data.draft_orders])
        self.write_json_file(self.suppliers_file, {code: contact.to_dict() for code, contact in self.data.suppliers.items()})
        self.write_json_file(self.customers_file, {code: contact.to_dict() for code, contact in self.data.customers.items()})
        self.write_json_file(self.stock_history_file, [change.to_dict() for change in self.data.stock_history])


if __name__ == "__main__":
    data = StoreData()
    Storage(data).load_data()
    print("Products loaded:", len(data.inventory))
    print("Orders loaded:", len(data.order_history))
    print("Draft orders loaded:", len(data.draft_orders))
