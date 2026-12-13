"""Tests: quantity checks. Normal inputs, invalid inputs, and limit values."""

import pytest

from validation import Validator


# ------------------------------------------------------------
# Validator.check_order_quantity: positive whole numbers only
# ------------------------------------------------------------

def test_quantity_normal():
    # No error means the test passes.
    Validator.check_order_quantity(3)


def test_quantity_one_is_allowed():
    # Limit: the smallest allowed value.
    Validator.check_order_quantity(1)


def test_quantity_zero_is_rejected():
    # Limit: just outside the allowed values.
    with pytest.raises(ValueError):
        Validator.check_order_quantity(0)


def test_quantity_negative_is_rejected():
    # Invalid input.
    with pytest.raises(ValueError):
        Validator.check_order_quantity(-2)


# ------------------------------------------------------------
# Validator.check_quantity: not more than the stock
# ------------------------------------------------------------

def test_quantity_equal_to_stock_is_allowed(sample_product):
    # Limit: exactly the stock (50) is allowed.
    Validator.check_quantity(sample_product, 50)


def test_quantity_more_than_stock_is_rejected(sample_product):
    # Limit: one more than the stock (51) is rejected.
    with pytest.raises(ValueError):
        Validator.check_quantity(sample_product, 51)
