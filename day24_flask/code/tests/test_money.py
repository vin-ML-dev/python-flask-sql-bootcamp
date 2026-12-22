"""Tests: price conversion with Money.to_money."""

from decimal import Decimal

from money import Money


def test_to_money_whole_number():
    assert Money.to_money(500) == Decimal("500.00")


def test_to_money_text_price():
    assert Money.to_money("499.99") == Decimal("499.99")


def test_to_money_rounds_to_two_places():
    # Limit: .005 rounds up, .004 rounds down.
    assert Money.to_money("12.345") == Decimal("12.35")
    assert Money.to_money("12.344") == Decimal("12.34")


def test_to_money_is_exact():
    # With float, 0.1 + 0.2 is 0.30000000000000004.
    assert Money.to_money("0.1") + Money.to_money("0.2") == Decimal("0.30")
