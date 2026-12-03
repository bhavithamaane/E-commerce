"""
Product catalog management (CRUD, stock/price updates, and undo history via Stack).
"""

from pathlib import Path
from typing import Any, Dict, Optional, Union
import pandas as pd

from modules.binary_search import binary_search_product
from modules.stack import Stack


class ProductManager:
    """Manage products inventory with Binary Search lookup and Stack-based undo."""

    COLUMNS = ["product_id", "product_name", "category", "price", "stock", "rating"]

    def __init__(self, products_df: Optional[pd.DataFrame] = None) -> None:
        if products_df is None:
            self.products_df = pd.DataFrame(columns=self.COLUMNS)
        else:
            self.products_df = products_df.copy()
        self._history_stack: Stack[pd.DataFrame] = Stack(max_size=50)

    def _save_snapshot(self) -> None:
        """Push current DataFrame state onto the undo stack before mutating."""
        self._history_stack.push(self.products_df.copy(deep=True))

    def get_all_products(self) -> pd.DataFrame:
        """Return a copy of the current products DataFrame."""
        return self.products_df.copy()

    def find_product(self, product_id: Any) -> Optional[Dict[str, Any]]:
        """Find a product by product_id using manual Binary Search."""
        return binary_search_product(self.products_df, product_id)

    def add_product(
        self,
        product_id: Any,
        product_name: str,
        category: str,
        price: float,
        stock: int,
        rating: float = 0.0,
    ) -> Dict[str, Any]:
        """Add a new product to the catalog."""
        if self.find_product(product_id) is not None:
            raise ValueError(f"Product ID '{product_id}' already exists.")
        if price < 0 or stock < 0 or not (0.0 <= rating <= 5.0):
            raise ValueError("Price/stock must be non-negative and rating must be between 0 and 5.")

        self._save_snapshot()
        new_row = {
            "product_id": product_id,
            "product_name": str(product_name).strip(),
            "category": str(category).strip(),
            "price": float(price),
            "stock": int(stock),
            "rating": float(rating),
        }
        self.products_df = pd.concat(
            [self.products_df, pd.DataFrame([new_row])],
            ignore_index=True,
        )
        return new_row

    def update_stock(self, product_id: Any, quantity_delta: int) -> int:
        """Adjust stock by quantity_delta (positive to restock, negative to deduct)."""
        product = self.find_product(product_id)
        if product is None:
            raise KeyError(f"Product ID '{product_id}' not found.")

        resolved_id = product["product_id"]
        mask = self.products_df["product_id"] == resolved_id
        current_stock = int(self.products_df.loc[mask, "stock"].iloc[0])
        new_stock = current_stock + int(quantity_delta)

        if new_stock < 0:
            raise ValueError(
                f"Insufficient stock for product '{resolved_id}': "
                f"current={current_stock}, delta={quantity_delta}."
            )

        self._save_snapshot()
        self.products_df.loc[mask, "stock"] = new_stock
        return new_stock

    def update_price(self, product_id: Any, new_price: float) -> float:
        """Update the catalog price of an existing product."""
        if new_price < 0:
            raise ValueError("Price cannot be negative.")
        product = self.find_product(product_id)
        if product is None:
            raise KeyError(f"Product ID '{product_id}' not found.")

        self._save_snapshot()
        mask = self.products_df["product_id"] == product["product_id"]
        self.products_df.loc[mask, "price"] = float(new_price)
        return float(new_price)

    def delete_product(self, product_id: Any) -> bool:
        """Remove a product from the catalog by product_id."""
        product = self.find_product(product_id)
        if product is None:
            return False

        self._save_snapshot()
        self.products_df = (
            self.products_df[self.products_df["product_id"] != product["product_id"]]
            .reset_index(drop=True)
        )
        return True

    def undo_last_action(self) -> bool:
        """Revert the most recent product modification using the Stack."""
        if self._history_stack.is_empty():
            return False
        self.products_df = self._history_stack.pop()
        return True

    def can_undo(self) -> bool:
        """Return True if there is an action available to undo."""
        return not self._history_stack.is_empty()

    def get_low_stock_products(self, threshold: int = 10) -> pd.DataFrame:
        """Return products whose stock is at or below the given threshold."""
        if self.products_df.empty:
            return self.products_df.copy()
        return (
            self.products_df[self.products_df["stock"] <= threshold]
            .sort_values("stock", ascending=True)
            .reset_index(drop=True)
        )

    def save_to_csv(self, file_path: Union[str, Path] = "data/products.csv") -> None:
        """Persist current products DataFrame to CSV."""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.products_df.to_csv(path, index=False)