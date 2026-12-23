"""
Day 15: class-based Inventory and Order Management System (Python version).

TOPICS:
1. Connecting the catalog, draft orders, and file storage
2. Menu code separate from calculations and data checks
3. Clear names and no repeated code (refactoring)
4. git status, git diff, branches, and pull requests

Complete workflow:
    load products -> prepare a draft order -> save its summary

Days 23-28: the same classes are also used by the Flask web app (web_app.py).
"""

from pathlib import Path
from data import StoreData
from products import ProductManager
from orders import OrderManager
from draft_orders import DraftOrderManager
from reports import SalesReport
from storage import Storage, DATA_FOLDER
from csv_files import CsvFiles
from summaries import OrderSummary
from contacts import ContactManager
from store_reports import StoreReports


class InventoryApp:
    """Connect the objects and run the 17-option menu."""

    def __init__(self, data_folder: Path = DATA_FOLDER):
        self.data = StoreData()
        self.products = ProductManager(self.data)
        self.orders = OrderManager(self.data, self.products)
        self.drafts = DraftOrderManager(self.data, self.products)
        self.reports = SalesReport(self.data)
        self.storage = Storage(self.data, data_folder)
        self.csv_files = CsvFiles(self.data, data_folder)
        self.summaries = OrderSummary(self.drafts, data_folder)
        # Day 24: suppliers and customers (used by the web app).
        self.suppliers = ContactManager(self.data.suppliers, "Supplier")
        self.customers = ContactManager(self.data.customers, "Customer")
        # Day 28: the reports of the web app.
        self.store_reports = StoreReports(self.data)

    def run(self) -> None:
        """
        Run the inventory and order management system.
        """

        # Load products and orders from the JSON files.
        try:

            self.storage.load_data()

        except ValueError as error:

            # Stop the program, so the damaged file is not overwritten.
            print("Error:", error)

            print("The program has stopped. Your data file was not changed.")

            return

        # Keep showing the menu until the user chooses Exit.
        while True:

            print("\n==========================================")

            print(" INVENTORY AND ORDER MANAGEMENT SYSTEM ")

            print("==========================================")

            print("1. Display All Products")

            print("2. Search Product")

            print("3. Add New Product")

            print("4. Update Product Details")

            print("5. Place Customer Order")

            print("6. View Order History")

            print("7. Cancel Customer Order")

            print("8. Return Ordered Product")

            print("9. Delete Product")

            print("10. Generate Sales Report")

            print("11. Add Stock")

            print("12. Import Products (CSV)")

            print("13. Export Low-Stock Report (CSV)")

            print("14. Create Draft Order")

            print("15. View Draft Orders")

            print("16. Save Order Summary")

            print("17. Exit")

            print("==========================================")

            try:

                choice = input(
                    "Enter your choice: "
                ).strip()

                # Run the method matching the user's choice.

                if choice == "1":

                    self.products.display_products()

                elif choice == "2":

                    self.products.search_product_menu()

                elif choice == "3":

                    self.products.add_product_menu()

                elif choice == "4":

                    self.products.update_product_menu()

                elif choice == "5":

                    self.orders.order_menu()

                elif choice == "6":

                    self.orders.order_history_menu()

                elif choice == "7":

                    self.orders.cancel_order_menu()

                elif choice == "8":

                    self.orders.return_product_menu()

                elif choice == "9":

                    self.products.delete_product_menu()

                elif choice == "10":

                    self.reports.sales_report_menu()

                elif choice == "11":

                    self.products.add_stock_menu()

                elif choice == "12":

                    self.csv_files.import_products_menu()

                elif choice == "13":

                    self.csv_files.export_report_menu()

                elif choice == "14":

                    self.drafts.draft_order_menu()

                elif choice == "15":

                    self.drafts.view_draft_orders_menu()

                elif choice == "16":

                    self.summaries.save_summary_menu()

                elif choice == "17":

                    print("\nThank you for using the system!")

                    break  # Stop the menu loop.

                else:

                    print("\nInvalid menu choice.")

                # Save to the files after any option that can change data.
                if choice in ["3", "4", "5", "7", "8", "9", "11", "12", "14"]:

                    self.storage.save_data()

            except Exception as error:

                # Catch unexpected errors so the application
                # does not immediately stop.
                # Useful for debugging unexpected problems.

                print("\nUnexpected application error:", error)


if __name__ == "__main__":
    InventoryApp().run()
