from decimal import Decimal
from main import InventoryApp
from money import Money
from validation import Validator


class CalculationChecks:
    def run(self) -> None:
        self.app = InventoryApp()

        print("========== 1. FLOAT VS DECIMAL ==========")

        print("float:  ", 0.1 + 0.2)

        print("Decimal:", Decimal("0.1") + Decimal("0.2"))

        print("float:  ", 1.10 * 3)

        print("Decimal:", Decimal("1.10") * 3)


        # ------------------------------------------------------------
        # 2. THE TO_MONEY HELPER
        # ------------------------------------------------------------

        print("\n========== 2. TO_MONEY HELPER ==========")

        print('to_money("499.99") =', Money.to_money("499.99"))

        print("to_money(500)      =", Money.to_money(500))

        print('to_money("12.345") =', Money.to_money("12.345"))


        # ------------------------------------------------------------
        # 3. POSITIVE WHOLE-NUMBER QUANTITIES
        # ------------------------------------------------------------

        print("\n========== 3. QUANTITY CHECKS ==========")

        for quantity in [3, 0, -2]:

            try:

                Validator.check_order_quantity(quantity)

                print(quantity, "-> valid")

            except ValueError as error:

                print(quantity, "->", error)

        for text in ["2.5", "abc"]:

            try:

                int(text)

            except ValueError:

                print(text, "-> rejected by int()")


        # ------------------------------------------------------------
        # 4. ORDER TOTAL WITH SEVERAL PRODUCTS
        # ------------------------------------------------------------

        print("\n========== 4. ORDER TOTAL ==========")

        # Practice products (only in memory, not saved to the files).
        self.app.products.add_product("PR102", "Mouse", 500, 50, "Accessories")

        self.app.products.add_product("PR105", "USB Cable", 200, 20, "Accessories")

        order = self.app.drafts.create_draft_order()

        self.app.drafts.add_item_to_draft(order, "PR102", 2)

        self.app.drafts.add_item_to_draft(order, "PR105", 3)

        for item in order.items:

            print(f"{item.quantity} x {item.name} @ Rs {item.unit_price} = Rs {item.line_total()}")

        print("Order Total: Rs", str(order.calculate_order_total()))

        print("Correct total (1600.00)?", str(order.calculate_order_total()) == "1600.00")


        # ------------------------------------------------------------
        # 5. SAVED PRICE DOES NOT CHANGE
        # ------------------------------------------------------------

        print("\n========== 5. SAVED PRICE CHECK ==========")

        # The store raises the price of Mouse in the catalog.
        self.app.products.find_product("PR102").price = 550

        print("Catalog price of Mouse now: Rs", Money.to_money(self.app.products.find_product("PR102").price))

        print("Price saved in the order:   Rs", str(order.items[0].unit_price))

        print("Order total is still:       Rs", str(order.calculate_order_total()))

        print("Saved price unchanged?", str(order.items[0].unit_price) == "500.00")


if __name__ == "__main__":
    CalculationChecks().run()
