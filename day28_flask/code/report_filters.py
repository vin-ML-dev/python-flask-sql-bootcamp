"""
Day 28: read and check the report filters from the web address.

Example: /sales-report?from_date=2026-12-01&to_date=2026-12-24&product=PR102

A wrong filter raises ValueError with a clear message, like api_checks.py.
"""

from datetime import date

from flask import request


def read_filters() -> dict:
    """
    Read the filters. A missing filter gets its starting value:
    from the first day of this month, to today, all products.
    """

    today = date.today()

    return {
        "from_date": request.args.get("from_date") or today.replace(day=1).isoformat(),
        "to_date": request.args.get("to_date") or today.isoformat(),
        "product": request.args.get("product", "").strip().upper()
    }


def check_date(text: str, label: str) -> str:
    """
    Return the date as text, like "2026-12-24". Raise ValueError if it is not a real date.
    """

    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        raise ValueError(f"{label} must be a real date, like 2026-12-24.")


def check_filters(filters: dict, inventory: dict) -> None:
    """
    Raise ValueError if a filter is wrong.
    """

    filters["from_date"] = check_date(filters["from_date"], "From date")
    filters["to_date"] = check_date(filters["to_date"], "To date")

    if filters["from_date"] > filters["to_date"]:
        raise ValueError("From date cannot be after To date.")

    if filters["product"] != "" and filters["product"] not in inventory:
        raise ValueError("Product not found.")


def check_limit(text: str) -> int:
    """
    Turn the low-stock limit into a whole number that is 0 or more.
    """

    try:
        limit = int(text)
    except ValueError:
        raise ValueError("Limit must be a whole number.")

    if limit < 0:
        raise ValueError("Limit cannot be negative.")

    return limit
