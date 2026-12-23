"""The shared data of one running application. No global mutable state."""

from stock_history import StockChange


class StoreData:
    def __init__(self):
        # The dictionary holds Product objects; the lists hold Order objects
        # and DraftOrder objects. Storage converts them to/from JSON.
        self.inventory = {}
        self.order_history = []
        self.draft_orders = []
        # Day 24: suppliers and customers (Contact objects), by code.
        self.suppliers = {}
        self.customers = {}
        # Day 28: every change of stock (StockChange objects), oldest first.
        self.stock_history = []

    def record_stock_change(self, product, change: int, reason: str) -> None:
        """
        Day 28: remember a stock change. Call this AFTER the stock has changed.
        """

        if change != 0:
            self.stock_history.append(
                StockChange(product.code, product.name, change, product.stock, reason)
            )
