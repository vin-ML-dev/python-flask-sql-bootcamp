"""Products and inventory management using classes and objects."""

from data import StoreData
from validation import Validator


class Product:
    """One product in the inventory."""

    def __init__(self, code: str, name: str, price: float, stock: int, category: str = "General"):
        self.code = code
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category

    def update_details(self, name: str, price: float, category: str) -> None:
        self.name = name
        self.price = price
        self.category = category

    def add_stock(self, quantity: int) -> int:
        self.stock += quantity
        return self.stock

    def remove_stock(self, quantity: int) -> None:
        self.stock -= quantity

    def format_line(self) -> str:
        """
        Return this product as one line of text.
        Day 15: used by display_products() and search_product_menu(),
        instead of repeating the same print code.
        """

        return (
            f"{self.code} | "
            f"{self.name} | "
            f"Rs {self.price} | "
            f"Stock: {self.stock} | "
            f"{self.category}"
        )

    def to_dict(self) -> dict:
        # Product code remains the key in products.json.
        return {"name": self.name, "price": self.price,
                "stock": self.stock, "category": self.category}

    @classmethod
    def from_dict(cls, code: str, data: dict):
        return cls(code, data["name"], data["price"], data["stock"], data["category"])


class ProductManager:
    """Manage the products in a shared StoreData object."""

    def __init__(self, data: StoreData):
        self.data = data


    def find_product(self, product_code: str) -> Product | None:
        """
        Find a product using its product code.
        Return None if the product does not exist.
        """

        # Remove extra spaces and convert code to uppercase.
        product_code = product_code.strip().upper()

        # .get() returns product details or None if not found.
        return self.data.inventory.get(product_code)

    def get_product(self, code: str) -> Product:
        """
        Return the product for a code.
        Raise ValueError if it is not found.

        Day 15: this replaces the same "find or error" code
        that was repeated in many methods.
        """

        product = self.find_product(code)

        if product is None:

            raise ValueError("Product not found.")

        return product

    def display_products(self) -> None:
        """
        Display all products in inventory.
        """

        print("\n========== PRODUCT INVENTORY ==========")

        # Check whether inventory is empty.
        if not self.data.inventory:

            print("No products available.")

            return

        # Display products one by one with numbering.
        for number, product in enumerate(
            self.data.inventory.values(), start=1
        ):

            print(f"{number}. {product.format_line()}")

    def search_product_menu(self) -> None:
        """
        Search for a product using its code.
        """

        print("\n========== SEARCH PRODUCT ==========")

        code = input("Enter Product Code: ").strip()

        # Reuse find_product() to search the inventory.
        product = self.find_product(code)

        if product is None:

            print("Error: Product not found.")

            return

        # Display details if the product exists.
        print("\nProduct Found!")

        print(product.format_line())

    def add_product(
        self,
        code: str,
        name: str,
        price: float,
        stock: int,
        category: str = "General"
    ) -> bool:
        """
        Add a new product after validating its information.
        """

        code = code.strip().upper()

        # Product code cannot be empty.
        if not code:

            raise ValueError("Product code cannot be empty.")

        # Product name cannot be empty.
        if not name.strip():

            raise ValueError("Product name cannot be empty.")

        # Prevent duplicate product codes.
        if code in self.data.inventory:

            raise ValueError("Product code already exists.")

        # Price must be greater than zero.
        if price <= 0:

            raise ValueError("Price must be greater than zero.")

        # Stock cannot be negative.
        if stock < 0:

            raise ValueError("Stock cannot be negative.")

        # Add the new product to the inventory.
        product = Product(code, name.strip(), price, stock, category.strip() or "General")

        self.data.inventory[code] = product

        # Day 28: remember the change.
        self.data.record_stock_change(product, stock, "Opening stock")

        return True

    def add_product_menu(self) -> None:
        """
        Collect product information and add a new product.
        """

        print("\n========== ADD NEW PRODUCT ==========")

        try:

            code = input("Product Code: ").strip()

            name = input("Product Name: ").strip()

            # Reuse safe input functions for numeric values.
            price = Validator.get_positive_float("Product Price: ")

            stock = Validator.get_integer("Initial Stock: ")

            category = input("Category: ").strip()

            # Call add_product() to validate and save the product.
            result = self.add_product(
                code,
                name,
                price,
                stock,
                category
            )

            if result:

                print("Product added successfully!")

        except ValueError as error:

            # Catch validation errors raised by add_product().
            print("Error:", error)

    def update_product(
        self,
        code: str,
        name: str,
        price: float,
        category: str
    ) -> bool:
        """
        Update an existing product.
        """

        # Find the existing product (ValueError if it does not exist).
        product = self.get_product(code)

        # Validate the new product name.
        if not name.strip():

            raise ValueError("Product name cannot be empty.")

        # Validate the new price.
        if price <= 0:

            raise ValueError("Price must be greater than zero.")

        # Update existing product details.
        product.update_details(name.strip(), price, category.strip())

        return True

    def update_product_menu(self) -> None:
        """
        Collect updated product information.
        """

        print("\n========== UPDATE PRODUCT ==========")

        try:

            code = input("Product Code: ").strip()

            name = input("New Product Name: ").strip()

            price = Validator.get_positive_float("New Price: ")

            category = input("New Category: ").strip()

            # Call the update method.
            self.update_product(
                code,
                name,
                price,
                category
            )

            print("Product updated successfully!")

        except (ValueError, KeyError) as error:

            # Catch invalid values and missing product errors.
            print("Error:", error)

    def delete_product(self, code: str) -> bool:
        """
        Delete a product if it has no outstanding orders.
        """

        code = code.strip().upper()

        # Check whether the product exists (ValueError if not).
        product = self.get_product(code)

        # Check whether the product has an active order.
        for order in self.data.order_history:

            if (
                order.product_code == code
                and order.status == "Completed"
            ):

                raise ValueError(
                    "Cannot delete a product with active orders."
                )

        # Delete the product from inventory.
        del self.data.inventory[code]

        # Day 28: its stock is gone too, so remember that.
        quantity = product.stock
        product.remove_stock(quantity)
        self.data.record_stock_change(product, -quantity, "Product deleted")

        return True

    def delete_product_menu(self) -> None:
        """
        Collect product code and delete product.
        """

        print("\n========== DELETE PRODUCT ==========")

        try:

            code = input("Enter Product Code: ").strip()

            # Ask for confirmation before deleting.
            confirmation = input(
                "Are you sure you want to delete? (yes/no): "
            ).strip().lower()

            if confirmation != "yes":

                print("Deletion cancelled.")

                return

            # Call delete_product() to validate and delete.
            self.delete_product(code)

            print("Product deleted successfully!")

        except (ValueError, KeyError) as error:

            print("Error:", error)

    def add_stock(self, code: str, quantity: int) -> int:
        """
        Add new stock to an existing product.
        Return the new stock.
        """

        # Find the product (ValueError if it does not exist).
        product = self.get_product(code)

        # Reuse the quantity check instead of repeating it.
        Validator.check_order_quantity(quantity)

        product.add_stock(quantity)

        # Day 28: remember the change.
        self.data.record_stock_change(product, quantity, "Stock received")

        return product.stock

    def add_stock_menu(self) -> None:
        """
        Collect product code and quantity, then add stock.
        """

        print("\n========== ADD STOCK ==========")

        try:

            code = input("Product Code: ").strip()

            quantity = Validator.get_positive_integer("Quantity Received: ")

            new_stock = self.add_stock(code, quantity)

            print("Stock added successfully!")

            print("New Stock:", new_stock)

        except (ValueError, KeyError) as error:

            print("Error:", error)


if __name__ == "__main__":
    ProductManager(StoreData()).display_products()
