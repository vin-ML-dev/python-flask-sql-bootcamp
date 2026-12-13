from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from products import Product

class Validator:
    """Reusable stateless helper methods."""

    @staticmethod
    def get_integer(message: str) -> int:
        """
        Get a valid whole number from the user.
        """

        while True:

            try:

                # Convert user input into an integer.
                value = int(input(message))

                return value

            except ValueError:

                # Runs when input cannot be converted into an integer.
                print("Error: Please enter a valid whole number.")

    @staticmethod
    def get_positive_integer(message: str) -> int:
        """
        Get a positive integer.
        Reject zero and negative numbers.
        """

        while True:

            try:

                # Reuse get_integer() to get a valid integer.
                value = Validator.get_integer(message)

                # Raise an error if the number is zero or negative.
                if value <= 0:

                    raise ValueError(
                        "Value must be greater than zero."
                    )

                return value

            except ValueError as error:

                # Display the error and ask again.
                print("Error:", error)

    @staticmethod
    def get_positive_float(message: str) -> float:
        """
        Get a positive decimal or whole number.
        """

        while True:

            try:

                # Convert user input into a decimal number.
                value = float(input(message))

                if value <= 0:

                    # Manually raise an error for invalid values.
                    raise ValueError(
                        "Price must be greater than zero."
                    )

                return value

            except ValueError as error:

                print("Error:", error)

    @staticmethod
    def get_discount(message: str) -> float:
        """
        Accept a discount between 0 and 100.
        """

        while True:

            try:

                value = float(input(message))

                # Discount cannot be less than 0 or greater than 100.
                if value < 0 or value > 100:

                    raise ValueError(
                        "Discount must be between 0 and 100."
                    )

                return value

            except ValueError as error:

                print("Error:", error)

    @staticmethod
    def check_stock(
        product: "Product",
        quantity: int
    ) -> None:
        """
        Check that the quantity is more than zero
        and that enough stock is available.
        Raise ValueError if not.

        Day 15: renamed from check_quantity, so it is not confused
        with check_order_quantity (which only checks the quantity).
        """

        # Quantity must be greater than zero.
        if quantity <= 0:

            raise ValueError(
                "Order quantity must be greater than zero."
            )

        # Check whether enough stock is available.
        if quantity > product.stock:

            raise ValueError(
                f"Only {product.stock} units are available."
            )

    @staticmethod
    def check_order_quantity(quantity: int) -> None:
        """
        Raise ValueError if the quantity is not a positive whole number.
        """

        # Decimal numbers (like 2.5) and text (like abc) are already
        # rejected by int() when the input is converted.

        # More than zero (no 0 or -2).
        # Day 14 fix: this was "quantity < 0", which allowed 0.
        # The limit test for 0 found the bug.
        if quantity <= 0:

            raise ValueError("Quantity must be a positive whole number.")


# Keep the original helper names usable in theory.md and earlier examples.
get_integer = Validator.get_integer
get_positive_integer = Validator.get_positive_integer
get_positive_float = Validator.get_positive_float
get_discount = Validator.get_discount
check_stock = Validator.check_stock
check_order_quantity = Validator.check_order_quantity
