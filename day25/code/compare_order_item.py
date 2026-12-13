from money import Money
from order_item import OrderItem


class OrderItemComparison:
    def run(self) -> None:
        print("========== 1. CREATE OBJECTS ==========")

        mouse = OrderItem("PR102", "Mouse", 500, 2)

        cable = OrderItem("PR105", "USB Cable", 200, 3)

        # Each object has its own attributes.
        print(mouse.name, "| Price:", mouse.unit_price, "| Quantity:", mouse.quantity)

        print(cable.name, "| Price:", cable.unit_price, "| Quantity:", cable.quantity)


        # ------------------------------------------------------------
        # 2. COMPARE WITH THE EARLIER CALCULATION
        # ------------------------------------------------------------

        print("\n========== 2. COMPARE RESULTS ==========")

        test_items = [
            ("PR102", "Mouse", 500, 2),
            ("PR105", "USB Cable", 200, 3),
            ("PR101", "Laptop", "55999.99", 1),
            ("PR103", "Keyboard", "1199.50", 4),
        ]

        for code, name, price, quantity in test_items:

            # Earlier way (Day 12): a calculation outside any class
            earlier_total = Money.to_money(price) * quantity

            # New way (Day 13): a method of the object
            item = OrderItem(code, name, price, quantity)

            class_total = item.line_total()

            print(f"\n{quantity} x {name}")

            print(f"Earlier function: Rs {earlier_total}")

            print(f"OrderItem method: Rs {class_total}")

            print("Same result?", earlier_total == class_total)


        # ------------------------------------------------------------
        # 3. A BAD ITEM CANNOT BE CREATED
        # ------------------------------------------------------------

        print("\n========== 3. INVALID QUANTITY ==========")

        try:

            OrderItem("PR102", "Mouse", 500, 0)

        except ValueError as error:

            print("Error:", error)


        # ------------------------------------------------------------
        # 4. CHANGE ONE OBJECT
        # ------------------------------------------------------------

        print("\n========== 4. CHANGE ONE OBJECT ==========")

        mouse.quantity = 4

        print("Mouse quantity:", mouse.quantity, "| Total: Rs", mouse.line_total())

        print("Cable quantity:", cable.quantity, "| Total: Rs", cable.line_total(), "(not changed)")


        # ------------------------------------------------------------
        # 5. TURN AN OBJECT INTO A DICTIONARY
        # ------------------------------------------------------------

        print("\n========== 5. TO_DICT ==========")

        print(cable.to_dict())


if __name__ == "__main__":
    OrderItemComparison().run()
