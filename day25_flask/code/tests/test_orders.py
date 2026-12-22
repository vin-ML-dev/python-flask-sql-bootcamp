"""Tests: order totals and saved prices."""

from decimal import Decimal

import pytest

from draft_orders import DraftOrder
from money import Money
from order_item import OrderItem


def test_line_total():
    # Arrange
    item = OrderItem("PR102", "Mouse", 500, 2)

    # Act
    actual = item.line_total()

    # Assert
    assert actual == Decimal("1000.00")


def test_line_total_matches_earlier_calculation():
    # The class must give the same result as the Day 12 calculation.
    item = OrderItem("PR103", "Keyboard", "1199.50", 4)

    earlier_total = Money.to_money("1199.50") * 4

    assert item.line_total() == earlier_total


def test_order_item_rejects_zero_quantity():
    with pytest.raises(ValueError):
        OrderItem("PR102", "Mouse", 500, 0)


def test_order_total_with_several_products():
    order = DraftOrder("D1001")

    order.add_item(OrderItem("PR102", "Mouse", 500, 2))

    order.add_item(OrderItem("PR105", "USB Cable", 200, 3))

    assert order.calculate_order_total() == Decimal("1600.00")


def test_saved_price_does_not_change(app):
    # The price is copied when the item is added to the draft.
    order = app.drafts.create_draft_order()

    item = app.drafts.add_item_to_draft(order, "PR102", 2)

    # The catalog price changes later.
    app.products.find_product("PR102").price = 550

    assert item.unit_price == Decimal("500.00")
