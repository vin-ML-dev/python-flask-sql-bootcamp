"""Confirmed customer orders and their management."""

from datetime import date
from data import StoreData
from products import ProductManager
from validation import Validator


class Order:
    """One confirmed customer order, including its original price."""

    def __init__(self, order_id: int, order_date: str, product_code: str,
                 product_name: str, quantity: int, returned_quantity: int,
                 unit_price: float, discount: float, total: float, status: str):
        self.order_id = order_id
        self.order_date = order_date
        self.product_code = product_code
        self.product_name = product_name
        self.quantity = quantity
        self.returned_quantity = returned_quantity
        self.unit_price = unit_price
        self.discount = discount
        self.total = total
        self.status = status

    def remaining_quantity(self) -> int:
        return self.quantity - self.returned_quantity

    def remaining_revenue(self) -> float:
        return self.total * self.remaining_quantity() / self.quantity

    def cancel(self) -> None:
        self.status = "Cancelled"

    def record_return(self, quantity: int) -> int:
        self.returned_quantity += quantity
        if self.returned_quantity == self.quantity:
            self.status = "Returned"
        return self.remaining_quantity()

    def to_dict(self) -> dict:
        return {"order_id": self.order_id, "order_date": self.order_date,
                "product_code": self.product_code, "product_name": self.product_name,
                "quantity": self.quantity, "returned_quantity": self.returned_quantity,
                "unit_price": self.unit_price, "discount": self.discount,
                "total": self.total, "status": self.status}

    @classmethod
    def from_dict(cls, data: dict):
        return cls(**data)


class OrderManager:
    def __init__(self, data: StoreData, products: ProductManager):
        self.data = data
        self.products = products


    def calculate_total(
        self,
        price: float,
        quantity: int,
        discount: float = 0
    ) -> float:
        """
        Calculate the final order amount.
        """

        # Calculate original amount.
        subtotal = price * quantity

        # Calculate discount amount.
        discount_amount = subtotal * discount / 100

        # Subtract discount from subtotal.
        total = subtotal - discount_amount

        return total

    def place_order(
        self,
        code: str,
        quantity: int,
        discount: float = 0
    ) -> Order:
        """
        Validate and place a customer order.

        Stock changes only after all validations pass.
        """

        code = code.strip().upper()

        # STEP 1: Find the product (ValueError if it does not exist).

        product = self.products.get_product(code)

        # STEP 2: Check whether enough stock is available.

        Validator.check_stock(product, quantity)

        # STEP 3: Validate the discount.

        if discount < 0 or discount > 100:

            raise ValueError(
                "Discount must be between 0 and 100."
            )

        # STEP 4: Calculate the final order amount.

        total = self.calculate_total(
            price=product.price,
            quantity=quantity,
            discount=discount
        )

        # STEP 5: Create a new order ID.
        # Orders are never removed from the history (cancelled orders stay),
        # so the next ID is 1001 + the number of orders.
        # This keeps working after the program restarts.

        order_id = 1001 + len(self.data.order_history)

        # STEP 6: Create an Order object.

        order = Order(order_id, str(date.today()), code, product.name,
                      quantity, 0, product.price, discount, total, "Completed")

        # STEP 7: Reduce stock after all validations pass.

        product.remove_stock(quantity)

        # Day 28: remember the change.
        self.data.record_stock_change(product, -quantity, f"Order {order_id}")

        # STEP 8: Save order in the order history list.

        self.data.order_history.append(order)

        # Return order details to the calling function.
        return order

    def order_menu(self) -> None:
        """
        Collect customer order information.
        """

        print("\n========== PLACE CUSTOMER ORDER ==========")

        try:

            code = input("Product Code: ").strip()

            # Get a valid positive quantity.
            quantity = Validator.get_positive_integer(
                "Order Quantity: "
            )

            # Get a valid discount between 0 and 100.
            discount = Validator.get_discount(
                "Discount Percentage: "
            )

            # Call place_order() to process the order.
            order = self.place_order(
                code,
                quantity,
                discount
            )

            # Display receipt using the returned Order object.
            print("\n========== ORDER RECEIPT ==========")

            print("Order ID:", order.order_id)

            print("Date:", order.order_date)

            print("Product:", order.product_name)

            print("Quantity:", order.quantity)

            print("Discount:", order.discount, "%")

            print("Total: Rs", order.total)

            print("\nOrder placed successfully!")

        except (ValueError, KeyError) as error:

            # Display the reason if the order fails.
            print("\nOrder Failed:", error)

    def order_history_menu(self) -> None:
        """
        Display all customer orders.
        """

        print("\n========== ORDER HISTORY ==========")

        # Check whether any orders exist.
        if not self.data.order_history:

            print("No orders available.")

            return

        # Display each order with numbering.
        for number, order in enumerate(
            self.data.order_history, start=1
        ):

            print(f"\nOrder Number: {number}")

            print("Order ID:", order.order_id)

            print("Date:", order.order_date)

            print("Product:", order.product_name)

            print("Quantity:", order.quantity)

            print("Returned:", order.returned_quantity)

            print("Total: Rs", order.total)

            print("Status:", order.status)

    def cancel_order(self, order_id: int) -> bool:
        """
        Cancel an order and restore its remaining quantity.
        """

        # Search for the order using its ID.
        for order in self.data.order_history:

            if order.order_id == order_id:

                # Only completed orders can be cancelled.
                if order.status != "Completed":

                    raise ValueError(
                        "Only completed orders can be cancelled."
                    )

                # Find the product related to this order.
                product = self.products.find_product(
                    order.product_code
                )

                if product is None:

                    raise KeyError("Product no longer exists.")

                # Calculate quantity not already returned.
                remaining_quantity = order.remaining_quantity()

                # Restore only the remaining quantity to stock.
                product.add_stock(remaining_quantity)

                # Day 28: remember the change.
                self.data.record_stock_change(product, remaining_quantity, f"Order {order_id} cancelled")

                # Change order status.
                order.cancel()

                return True

        # Raise KeyError if no matching order is found.
        raise KeyError("Order ID not found.")

    def cancel_order_menu(self) -> None:
        """
        Collect order ID and cancel the order.
        """

        print("\n========== CANCEL ORDER ==========")

        try:

            order_id = Validator.get_positive_integer(
                "Enter Order ID: "
            )

            # Call cancel_order() to cancel and restore stock.
            self.cancel_order(order_id)

            print("Order cancelled successfully!")

            print("Remaining product quantity restored.")

        except (ValueError, KeyError) as error:

            print("Error:", error)

    def return_product(
        self,
        order_id: int,
        quantity: int
    ) -> int:
        """
        Return products from a completed order.

        Restore stock only after successful validation.

        Return the remaining returnable quantity.
        """

        # Return quantity must be positive.
        if quantity <= 0:

            raise ValueError(
                "Return quantity must be greater than zero."
            )

        # Search for the order using its ID.
        for order in self.data.order_history:

            if order.order_id == order_id:

                # Cancelled orders cannot be returned.
                if order.status != "Completed":

                    raise ValueError(
                        "Cancelled orders cannot be returned."
                    )

                # Calculate how many units can still be returned.
                remaining = order.remaining_quantity()

                # Prevent returning more than the ordered quantity.
                if quantity > remaining:

                    raise ValueError(
                        f"Only {remaining} units can be returned."
                    )

                # Find the product in inventory.
                product = self.products.find_product(
                    order.product_code
                )

                if product is None:

                    raise KeyError("Product not found.")

                # Update stock after all checks pass.
                product.add_stock(quantity)

                # Day 28: remember the change.
                self.data.record_stock_change(product, quantity, f"Order {order_id} returned")

                # Keep track of the total returned quantity.
                return order.record_return(quantity)

        raise KeyError("Order ID not found.")

    def return_product_menu(self) -> None:
        """
        Collect return information.
        """

        print("\n========== RETURN ORDERED PRODUCT ==========")

        try:

            order_id = Validator.get_positive_integer(
                "Enter Order ID: "
            )

            quantity = Validator.get_positive_integer(
                "Enter Return Quantity: "
            )

            # Process the return and get remaining quantity.
            remaining = self.return_product(
                order_id,
                quantity
            )

            print("\nProduct returned successfully!")

            print("Remaining Returnable Quantity:", remaining)

        except (ValueError, KeyError) as error:

            print("\nReturn Failed:", error)
