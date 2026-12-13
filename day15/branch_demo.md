# Day 15: Branch and Pull Request Demo (class-based code)

**Improvement:** show the stock status (Out of stock / Low stock / In stock) in the product list.

## 1. Create a branch

```bash
git switch main
git pull
git switch -c show-stock-status
```

## 2. Change `products.py`

**a) Add a class attribute** at the top of the `Product` class:

```python
class Product:
    """One product in the inventory."""

    # Products with stock at or below this number are "low stock".
    LOW_STOCK_LIMIT = 10
```

**b) Add this method** to the `Product` class, just above `format_line`:

```python
    def stock_status(self) -> str:
        """
        Return the stock status: Out of stock, Low stock, or In stock.
        """

        if self.stock == 0:

            return "Out of stock"

        if self.stock <= self.LOW_STOCK_LIMIT:

            return "Low stock"

        return "In stock"
```

**c) In `format_line`, change the stock line** to:

```python
            f"Stock: {self.stock} ({self.stock_status()}) | "
```

## 3. Change `csv_files.py` (don't repeat the limit)

In the `CsvFiles` class, replace `LOW_STOCK_LIMIT = 10` with:

```python
    # Reuse the same limit as Product.stock_status().
    LOW_STOCK_LIMIT = Product.LOW_STOCK_LIMIT
```

> Now the limit is written in **one place**. The product list and the low-stock report always agree.

## 4. Add a test: `tests/test_stock_status.py`

```python
"""Test: Product.stock_status (branch: show-stock-status)."""

from products import Product


def test_stock_status():
    assert Product("PR1", "Pen", 10, 0).stock_status() == "Out of stock"
    assert Product("PR2", "Pen", 10, 10).stock_status() == "Low stock"
    assert Product("PR3", "Pen", 10, 11).stock_status() == "In stock"
```

## 5. Check, review, and commit

```bash
pytest -v              # 24 passed
python main.py         # option 1 shows the stock status
git status
git diff
git add .
git commit -m "Show stock status in the product list"
```

Product list after the change:
```
1. PR101 | Laptop | Rs 55000 | Stock: 10 (Low stock) | Electronics
2. PR102 | Mouse | Rs 500 | Stock: 50 (In stock) | Accessories
```

## 6. Push the branch and open a pull request

```bash
git push -u origin show-stock-status
```

On GitHub: **Compare & pull request** → write a title and description → **Create pull request** →
check **Files changed** → **Merge pull request** → **Confirm merge**.

## 7. Update your local main

```bash
git switch main
git pull
```
