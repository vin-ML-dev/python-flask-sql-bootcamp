"""
Day 15: save a readable order summary file.

JSON files are for the program.
A summary text file is for people (to print or send).
"""

from pathlib import Path

from draft_orders import DraftOrder, DraftOrderManager
from storage import DATA_FOLDER


class OrderSummary:
    """Build and save summary files for draft orders."""

    def __init__(self, drafts: DraftOrderManager, data_folder: Path = DATA_FOLDER):
        self.drafts = drafts

        # The folder for summary files: data/summaries
        self.summary_folder = Path(data_folder) / "summaries"

    # ------------------------------------------------------------
    # LOGIC: NO INPUT, NO PRINT
    # ------------------------------------------------------------

    @staticmethod
    def build_summary_text(order: DraftOrder) -> str:
        """
        Return the order summary as text.
        """

        lines = [
            "ORDER SUMMARY",
            f"Order ID: {order.order_id}",
            f"Created: {order.created_at}",
            f"Status: {order.status}",
            ""
        ]

        for item in order.items:

            lines.append(item.format_line())

        lines.append("")

        lines.append(f"Total: Rs {order.calculate_order_total()}")

        # Join the lines with a new line between them.
        return "\n".join(lines) + "\n"

    def save_order_summary(self, order: DraftOrder) -> Path:
        """
        Save the order summary to a text file, like data/summaries/D1001.txt.
        Return the path of the file.
        """

        # Create the folder if it does not exist.
        self.summary_folder.mkdir(parents=True, exist_ok=True)

        path = self.summary_folder / f"{order.order_id}.txt"

        with open(path, "w", encoding="utf-8") as file:

            file.write(self.build_summary_text(order))

        return path

    # ------------------------------------------------------------
    # MENU: ASKS THE USER AND SHOWS THE RESULT
    # ------------------------------------------------------------

    def save_summary_menu(self) -> None:
        """
        Ask for a draft order ID and save its summary file.
        """

        print("\n========== SAVE ORDER SUMMARY ==========")

        try:

            order_id = input("Draft Order ID (for example D1001): ")

            order = self.drafts.get_draft_order(order_id)

            path = self.save_order_summary(order)

            print(self.build_summary_text(order))

            print(f"Summary saved: data/summaries/{path.name}")

        except ValueError as error:

            print("Error:", error)
