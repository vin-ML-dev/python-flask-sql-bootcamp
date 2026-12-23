"""
Day 28: check the reports against the saved JSON files.

Run:  python report_checks.py

It reads the files directly and adds the numbers again, in a different way.
If both ways give the same answer, we can trust the report.
It only reads. It does not change any data.
"""

import json
from decimal import Decimal

from main import InventoryApp
from storage import DATA_FOLDER

ALL_SALES = {"from_date": "2000-01-01", "to_date": "2999-12-31", "product": ""}


def read_file(name: str, empty_value):
    path = DATA_FOLDER / name
    if not path.exists():
        return empty_value
    return json.loads(path.read_text(encoding="utf-8"))


def check_sales(store) -> None:
    print("========== 1. SALES ==========")

    # From the files
    total = Decimal("0")
    for order in read_file("draft_orders.json", []):
        if order["status"] == "Confirmed":
            total = total + Decimal(order["total"])
    for order in read_file("orders.json", []):
        if order["status"] == "Completed":
            kept = order["quantity"] - order["returned_quantity"]
            total = total + Decimal(str(order["total"])) * kept / order["quantity"]
    total = total.quantize(Decimal("0.01"))

    # From the report
    report = store.store_reports.sales_totals(store.store_reports.sales(ALL_SALES))

    print("Files: Rs", total)
    print("Report: Rs", report["revenue"])
    print("Same result?", total == report["revenue"])


def check_stock(store) -> None:
    print("\n========== 2. STOCK ==========")
    print("All the changes of a product, added together, must be its stock now.\n")

    history = store.data.stock_history

    for code, product in read_file("products.json", {}).items():
        added = sum(change.change for change in history if change.code == code)
        print(f"{product['name']}: history {added}, stock {product['stock']}, same? {added == product['stock']}")


if __name__ == "__main__":
    store = InventoryApp()
    store.storage.load_data()

    check_sales(store)
    check_stock(store)
