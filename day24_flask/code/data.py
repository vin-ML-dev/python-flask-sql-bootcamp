"""The shared data of one running application. No global mutable state."""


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
