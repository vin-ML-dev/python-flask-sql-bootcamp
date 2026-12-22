# ============================================================
# ORDER ITEM: A CLASS FOR ONE PRODUCT LINE IN AN ORDER
#
# TOPICS:
# 1. Classes and objects
# 2. __init__ and self
# 3. Attributes (data) and methods (actions)
# 4. Reusing existing functions inside a class
# ============================================================

# Built-in module for exact decimal numbers
from decimal import Decimal

# Reuse our existing, tested functions
from money import Money
from validation import Validator


class OrderItem:
    """
    One product line in an order:
    product code, name, unit price, and quantity.
    """

    # ------------------------------------------------------------
    # SET STARTING VALUES
    # ------------------------------------------------------------

    def __init__(
        self,
        code: str,
        name: str,
        unit_price,
        quantity: int
    ) -> None:
        """
        Runs automatically when a new OrderItem is created.
        """

        # Reuse: reject 0 or negative quantities.
        # A bad item cannot even be created.
        Validator.check_order_quantity(quantity)

        # Attributes: the data of this object.
        self.code = code.strip().upper()

        self.name = name

        # Reuse: save the price as an exact Decimal.
        self.unit_price = Money.to_money(unit_price)

        self.quantity = quantity

    # ------------------------------------------------------------
    # METHODS: THE ACTIONS OF THIS OBJECT
    # ------------------------------------------------------------

    def line_total(self) -> Decimal:
        """
        Return unit price x quantity.
        """

        return self.unit_price * self.quantity

    def format_line(self) -> str:
        """
        Return this item as one line of text.
        Day 15: used by the draft menus and the order summary file.
        """

        return (
            f"{self.quantity} x {self.name} "
            f"@ Rs {self.unit_price} = Rs {self.line_total()}"
        )

    def to_dict(self) -> dict:
        """
        Return the item as a dictionary, ready to save in JSON.
        JSON cannot store Decimal, so money is saved as text.
        """

        return {

            "code": self.code,

            "name": self.name,

            "unit_price": str(self.unit_price),

            "quantity": self.quantity,

            "line_total": str(self.line_total())

        }

    @classmethod
    def from_dict(cls, data: dict):
        """Recreate an item using the saved price, not the catalog price."""
        return cls(data["code"], data["name"], data["unit_price"], data["quantity"])
