"""Sales reporting for one StoreData object."""

from data import StoreData


class SalesReport:
    def __init__(self, data: StoreData):
        self.data = data

    def generate_sales_report(self) -> dict:
        """
        Calculate sales statistics from completed orders.
        """

        # Initialize counters and totals.
        completed_orders = 0

        cancelled_orders = 0

        returned_orders = 0

        total_items_sold = 0

        total_revenue = 0

        # Check every order in the order history.
        for order in self.data.order_history:

            if order.status == "Completed":

                completed_orders += 1

                # Count only units that have not been returned.
                total_items_sold += order.remaining_quantity()

                # Calculate revenue after accounting for returns.
                total_revenue += order.remaining_revenue()

            elif order.status == "Cancelled":

                cancelled_orders += 1

            elif order.status == "Returned":

                returned_orders += 1

        # Return all report values together in a dictionary.
        return {

            "total_orders": len(self.data.order_history),

            "completed_orders": completed_orders,

            "cancelled_orders": cancelled_orders,

            "returned_orders": returned_orders,

            "total_items_sold": total_items_sold,

            "total_revenue": total_revenue

        }

    def sales_report_menu(self) -> None:
        """
        Display sales report.
        """

        print("\n========== SALES REPORT ==========")

        # Get calculated sales information.
        report = self.generate_sales_report()

        print("Total Orders:", report["total_orders"])

        print("Completed Orders:", report["completed_orders"])

        print("Cancelled Orders:", report["cancelled_orders"])

        print("Fully Returned Orders:", report["returned_orders"])

        print("Total Items Sold:", report["total_items_sold"])

        print(
            "Total Revenue: Rs",
            round(report["total_revenue"], 2)
        )
