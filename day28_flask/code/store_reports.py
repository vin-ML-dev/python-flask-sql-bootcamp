"""
Day 28: the reports of the online store.

Each method returns a list of rows. A row is a dictionary, so the same rows
are used for the web page AND for the CSV file. The two always agree.

There is no input() and no print() here (the Day 15 rule).
"""

from data import StoreData
from money import Money


def get_date(row: dict) -> str:
    """Used for sorting: the date and time of a row."""
    return row["date"]


def get_stock(row: dict) -> int:
    """Used for sorting: the stock of a row."""
    return row["stock"]


class StoreReports:
    """Make the sales, low-stock, and stock-history reports."""

    def __init__(self, data: StoreData):
        self.data = data

    # ------------------------------------------------------------
    # SALES
    # ------------------------------------------------------------

    def all_sales(self) -> list:
        """
        One row for each product that was sold.
        Drafts and cancelled orders are not sales.
        """

        rows = []

        # Orders from the online store and the API (D1001, D1002, ...)
        for order in self.data.draft_orders:
            if order.status == "Confirmed":
                for item in order.items:
                    rows.append({
                        "date": order.created_at,
                        "order_id": order.order_id,
                        "code": item.code,
                        "product": item.name,
                        "quantity": item.quantity,
                        "total": item.line_total()
                    })

        # Orders from the old terminal menu (1001, 1002, ...)
        for order in self.data.order_history:
            if order.status == "Completed":
                rows.append({
                    "date": order.order_date,
                    "order_id": str(order.order_id),
                    "code": order.product_code,
                    "product": order.product_name,
                    "quantity": order.remaining_quantity(),
                    "total": Money.to_money(order.remaining_revenue())
                })

        return rows

    def sales(self, filters: dict) -> list:
        """
        The sales that match the filters, newest first.
        """

        rows = [row for row in self.all_sales() if self.matches(row, filters)]

        return sorted(rows, key=get_date, reverse=True)

    @staticmethod
    def sales_totals(rows: list) -> dict:
        """
        Add up the sales rows.
        """

        # A set has no duplicates: an order with 2 products is counted once.
        orders = set()
        units = 0
        revenue = Money.to_money(0)

        for row in rows:
            orders.add(row["order_id"])
            units = units + row["quantity"]
            revenue = revenue + row["total"]

        return {"orders": len(orders), "units": units, "revenue": revenue}

    # ------------------------------------------------------------
    # LOW STOCK
    # ------------------------------------------------------------

    def low_stock(self, limit: int) -> list:
        """
        The products with this stock or less, lowest first.
        """

        rows = []

        for product in self.data.inventory.values():
            if product.stock <= limit:
                rows.append({
                    "code": product.code,
                    "product": product.name,
                    "category": product.category,
                    "stock": product.stock
                })

        return sorted(rows, key=get_stock)

    # ------------------------------------------------------------
    # STOCK HISTORY
    # ------------------------------------------------------------

    def stock_history(self, filters: dict) -> list:
        """
        The stock changes that match the filters, newest first.
        """

        rows = []

        # reversed: changes are saved in order, so the newest is the last one.
        for change in reversed(self.data.stock_history):
            row = {
                "date": change.created_at,
                "code": change.code,
                "product": change.name,
                "change": change.change,
                "stock_after": change.stock_after,
                "reason": change.reason
            }

            if self.matches(row, filters):
                rows.append(row)

        return rows

    # ------------------------------------------------------------
    # FILTERS
    # ------------------------------------------------------------

    @staticmethod
    def matches(row: dict, filters: dict) -> bool:
        """
        True if the row is between the two dates, and has the right product.
        """

        # "2026-12-24 10:30:45" -> "2026-12-24"
        day = row["date"][:10]

        # Dates with the year first sort correctly as text (Day 12).
        if day < filters["from_date"] or day > filters["to_date"]:
            return False

        # An empty product means "all products".
        return filters["product"] == "" or row["code"] == filters["product"]
