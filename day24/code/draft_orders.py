"""Draft orders keep OrderItem objects until they are saved to JSON."""

from datetime import datetime
from decimal import Decimal
from data import StoreData
from money import Money
from order_item import OrderItem
from products import ProductManager
from validation import Validator


class DraftOrder:
    def __init__(self, order_id: str, created_at: str | None = None, status: str = "Draft"):
        self.order_id = order_id
        self.created_at = created_at if created_at is not None else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status = status
        self.items = []

    def add_item(self, item: OrderItem) -> None:
        self.items.append(item)

    def calculate_order_total(self) -> Decimal:
        total = Money.to_money(0)
        for item in self.items:
            total += item.line_total()
        return total

    def to_dict(self) -> dict:
        return {"order_id": self.order_id, "created_at": self.created_at,
                "status": self.status, "items": [item.to_dict() for item in self.items],
                "total": str(self.calculate_order_total())}

    @classmethod
    def from_dict(cls, data: dict):
        order = cls(data["order_id"], data["created_at"], data["status"])
        for item in data["items"]:
            order.add_item(OrderItem.from_dict(item))
        return order


class DraftOrderManager:
    def __init__(self, data: StoreData, products: ProductManager):
        self.data = data
        self.products = products

    def create_draft_order(self) -> DraftOrder:
        order = DraftOrder(f"D{1001 + len(self.data.draft_orders)}")
        self.data.draft_orders.append(order)
        return order

    def get_draft_order(self, order_id: str) -> DraftOrder:
        """
        Return the draft order with this ID.
        Raise ValueError if it is not found.
        """

        order_id = order_id.strip().upper()

        for order in self.data.draft_orders:

            if order.order_id == order_id:

                return order

        raise ValueError("Draft order not found.")

    def add_item_to_draft(self, order: DraftOrder, code: str, quantity: int) -> OrderItem:
        # Find the product (ValueError if it does not exist).
        product = self.products.get_product(code)
        # Copy the price now; later changes to the Product do not affect it.
        item = OrderItem(code, product.name, product.price, quantity)
        order.add_item(item)
        return item

    def calculate_order_total(self, order: DraftOrder) -> Decimal:
        return order.calculate_order_total()

    def draft_order_menu(self) -> None:
        """
        Create a draft order and add several products to it.
        """

        print("\n========== CREATE DRAFT ORDER ==========")

        order = self.create_draft_order()

        # Show the date and time in a format that people read easily.
        created = datetime.now().strftime("%d-%m-%Y %I:%M %p")

        print(f"Draft order {order.order_id} created on {created}")

        print("Press Enter without a product code to finish.")

        while True:

            code = input("\nProduct Code: ").strip()

            # An empty product code means "finished".
            if code == "":

                break

            # Check the product first, before asking for the quantity.
            if self.products.find_product(code) is None:

                print("Error: Product not found.")

                continue

            try:

                quantity = Validator.get_integer("Quantity: ")

                item = self.add_item_to_draft(order, code, quantity)

                print("Added:", item.format_line())

            except (ValueError, KeyError) as error:

                print("Error:", error)

        # Do not keep an empty draft.
        if not order.items:

            self.data.draft_orders.remove(order)

            print("\nNo products added. Draft order removed.")

            return

        print(f"\nOrder Total: Rs {order.calculate_order_total()}")

        print("Draft order saved.")

    def view_draft_orders_menu(self) -> None:
        """
        Show all draft orders with their saved prices.
        """

        print("\n========== DRAFT ORDERS ==========")

        if not self.data.draft_orders:

            print("No draft orders.")

            return

        for order in self.data.draft_orders:

            print(f"\nOrder ID: {order.order_id}")

            print("Created:", order.created_at)

            print("Status:", order.status)

            for item in order.items:

                print(" ", item.format_line())

            print(f"Total: Rs {order.calculate_order_total()}")
