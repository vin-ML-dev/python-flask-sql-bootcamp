from decimal import Decimal, ROUND_HALF_UP

class Money:
    """Reusable stateless helper methods."""

    @staticmethod
    def to_money(value) -> Decimal:
        """
        Convert a price to an exact Decimal amount in Rs,
        with 2 decimal places.

        Examples:
            to_money("499.99") -> 499.99
            to_money(500)      -> 500.00
            to_money("12.345") -> 12.35
        """

        # Turn the value into text first, then into an exact Decimal.
        # Keep exactly 2 decimal places and round .005 and above up.
        return Decimal(str(value)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )


# Keep the original helper names usable in theory.md and earlier examples.
to_money = Money.to_money
