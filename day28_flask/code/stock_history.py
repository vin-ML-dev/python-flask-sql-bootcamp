"""
Day 28: one line in the stock history.

Every time stock changes, we save WHAT changed, WHEN, and WHY.
"""

from datetime import datetime


class StockChange:
    """One change of the stock of one product."""

    def __init__(self, code: str, name: str, change: int, stock_after: int,
                 reason: str, created_at: str | None = None):
        self.code = code
        self.name = name

        # +5 means 5 units came in. -2 means 2 units went out.
        self.change = change
        self.stock_after = stock_after
        self.reason = reason
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> dict:
        return {"created_at": self.created_at, "code": self.code, "name": self.name,
                "change": self.change, "stock_after": self.stock_after, "reason": self.reason}

    @classmethod
    def from_dict(cls, data: dict):
        return cls(data["code"], data["name"], data["change"], data["stock_after"],
                   data["reason"], data["created_at"])
