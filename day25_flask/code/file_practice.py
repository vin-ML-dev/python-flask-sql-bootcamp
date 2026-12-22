from storage import DATA_FOLDER, Storage


class FilePractice:
    def run(self) -> None:
        # 1. A good file
        products = Storage.read_json_file(DATA_FOLDER / "products.json", {})

        print("Good file:", len(products), "products loaded")


        # 2. A missing file
        products = Storage.read_json_file(DATA_FOLDER / "missing.json", {})

        print("Missing file:", products)


        # 3. A file with invalid data
        try:

            products = Storage.read_json_file(DATA_FOLDER / "broken_products.json", {})

        except ValueError as error:

            print("Damaged file:", error)


if __name__ == "__main__":
    FilePractice().run()
