"""
SQLite database persistence layer for storing and syncing products and sales data.
"""

from pathlib import Path
import sqlite3
from typing import Any, Iterable, Optional, Tuple, Union
import pandas as pd


class DatabaseManager:
    """Manage SQLite storage for products and sales tables."""

    def __init__(self, db_path: Union[str, Path] = "data/ecommerce.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize_database()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def initialize_database(self) -> None:
        """Create products and sales tables if they do not exist."""
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    product_id TEXT PRIMARY KEY,
                    product_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    price REAL NOT NULL,
                    stock INTEGER NOT NULL,
                    rating REAL NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS sales (
                    order_id TEXT NOT NULL,
                    product_id TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    order_date TEXT,
                    status TEXT NOT NULL,
                    sales_price REAL NOT NULL,
                    FOREIGN KEY (product_id) REFERENCES products (product_id)
                )
                """
            )
            conn.commit()

    def save_products(self, products_df: pd.DataFrame, if_exists: str = "replace") -> None:
        """Write a products DataFrame to the SQLite products table."""
        df_to_save = products_df.copy()
        df_to_save["product_id"] = df_to_save["product_id"].astype(str)
        with self._connect() as conn:
            df_to_save.to_sql("products", conn, if_exists=if_exists, index=False)

    def save_sales(self, sales_df: pd.DataFrame, if_exists: str = "replace") -> None:
        """Write a sales DataFrame to the SQLite sales table."""
        df_to_save = sales_df.copy()
        df_to_save["order_id"] = df_to_save["order_id"].astype(str)
        df_to_save["product_id"] = df_to_save["product_id"].astype(str)
        if "order_date" in df_to_save.columns:
            df_to_save["order_date"] = pd.to_datetime(
                df_to_save["order_date"], errors="coerce"
            ).dt.strftime("%Y-%m-%d")
        with self._connect() as conn:
            df_to_save.to_sql("sales", conn, if_exists=if_exists, index=False)

    def fetch_products(self) -> pd.DataFrame:
        """Read all rows from the products table."""
        with self._connect() as conn:
            df = pd.read_sql_query("SELECT * FROM products", conn)
        if not df.empty:
            numeric_ids = pd.to_numeric(df["product_id"], errors="coerce")
            if numeric_ids.notna().all() and (numeric_ids % 1 == 0).all():
                df["product_id"] = numeric_ids.astype(int)
        return df

    def fetch_sales(self) -> pd.DataFrame:
        """Read all rows from the sales table."""
        with self._connect() as conn:
            df = pd.read_sql_query("SELECT * FROM sales", conn)
        if not df.empty:
            for col in ("order_id", "product_id"):
                numeric_ids = pd.to_numeric(df[col], errors="coerce")
                if numeric_ids.notna().all() and (numeric_ids % 1 == 0).all():
                    df[col] = numeric_ids.astype(int)
            df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
        return df

    def sync_from_csv(
        self,
        products_csv: Union[str, Path] = "data/products.csv",
        sales_csv: Union[str, Path] = "data/sales.csv",
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Load CSV files and persist them into SQLite."""
        from modules.data_loader import load_datasets

        products_df, sales_df = load_datasets(products_csv, sales_csv)
        self.save_products(products_df)
        self.save_sales(sales_df)
        return products_df, sales_df

    def export_to_csv(
        self,
        products_csv: Union[str, Path] = "data/products.csv",
        sales_csv: Union[str, Path] = "data/sales.csv",
    ) -> None:
        """Export SQLite tables back out to CSV files."""
        products_df = self.fetch_products()
        sales_df = self.fetch_sales()

        Path(products_csv).parent.mkdir(parents=True, exist_ok=True)
        Path(sales_csv).parent.mkdir(parents=True, exist_ok=True)

        products_df.to_csv(products_csv, index=False)
        sales_df.to_csv(sales_csv, index=False)

    def execute_query(
        self,
        query: str,
        params: Optional[Iterable[Any]] = None,
    ) -> pd.DataFrame:
        """Execute a custom read-only SQL query and return results as a DataFrame."""
        with self._connect() as conn:
            return pd.read_sql_query(query, conn, params=params or ())