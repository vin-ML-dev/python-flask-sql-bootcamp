"""
Day 24: checks for values typed in an HTML form.

Form values are always TEXT, so numbers must be converted first.
Every check raises ValueError with a clear message, like api_checks.py.
"""

import math


def read_price(text: str) -> float:
    """
    Turn the price text into a number.
    """

    try:
        price = float(text)
    except ValueError:
        raise ValueError("Price must be a number.")

    # float() also accepts the words "nan" and "inf". They are not real prices.
    if not math.isfinite(price):
        raise ValueError("Price must be a number.")

    return price


def read_stock(text: str) -> int:
    """
    Turn the stock text into a whole number.
    """

    try:
        return int(text)
    except ValueError:
        raise ValueError("Stock must be a whole number.")
