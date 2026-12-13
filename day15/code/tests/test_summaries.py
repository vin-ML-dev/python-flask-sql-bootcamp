"""Tests (Day 15): get_product and order summaries."""

import pytest

from order_item import OrderItem
from summaries import OrderSummary


@pytest.fixture
def sample_draft(app):
    """
    A draft order with 2 products, made with the app fixture.
    """

    order = app.drafts.create_draft_order()

    app.drafts.add_item_to_draft(order, "PR102", 2)

    app.drafts.add_item_to_draft(order, "PR105", 3)

    return order


def test_get_product_missing_code_is_rejected(app):
    with pytest.raises(ValueError):
        app.products.get_product("ZZ999")


def test_item_format_line():
    item = OrderItem("PR102", "Mouse", 500, 2)

    assert item.format_line() == "2 x Mouse @ Rs 500.00 = Rs 1000.00"


def test_summary_text_has_items_and_total(sample_draft):
    text = OrderSummary.build_summary_text(sample_draft)

    assert "Order ID: D1001" in text
    assert "3 x USB Cable @ Rs 200.00 = Rs 600.00" in text
    assert "Total: Rs 1600.00" in text


def test_save_summary_file(app, sample_draft):
    # The app fixture uses a temporary data folder,
    # so the file is saved there, not in the real data folder.
    path = app.summaries.save_order_summary(sample_draft)

    assert path.name == "D1001.txt"
    assert path.read_text(encoding="utf-8") == OrderSummary.build_summary_text(sample_draft)
