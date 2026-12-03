"""
Data loading and preprocessing utilities for products.csv and sales.csv.
"""

from pathlib import Path
from typing import Tuple, Union
import pandas as pd


PRODUCT_REQUIRED_COLUMNS = {
    "product_id",
    "product_name",
    "category",
    "price",
    "stock",
    "rating",
}

SALES_REQUIRED_COLUMNS = {
    "order_id",
    "product_id",
    "quantity",
    "order_date",
    "status",
    "sales_price",
}


def _validate_columns(df: pd.DataFrame, required_cols: set, source_name: str) -> None:
    """Ensure all required columns are present in the loaded DataFrame."""
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(
            f"Missing required columns in {source_name}: {sorted(missing)}"
        )


def _normalize_id_series(series: pd.Series) -> pd.Series:
    """
    Standardize ID columns so merges and lookups work reliably.
    Converts numeric-only IDs to Int64/int when possible; otherwise strips strings.
    """
    if pd.api.types.is_numeric_dtype(series):
        return series
    stripped = series.astype(str).str.strip()
    numeric_attempt = pd.to_numeric(stripped, errors="coerce")
    if numeric_attempt.notna().all() and (numeric_attempt % 1 == 0).all():
        return numeric_attempt.astype(int)
    return stripped


def load_products(file_path: Union[str, Path] = "data/products.csv") -> pd.DataFrame:
    """
    Load and clean products.csv.

    Columns expected:
        product_id, product_name, category, price, stock, rating
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Products file not found: {path}")

    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    _validate_columns(df, PRODUCT_REQUIRED_COLUMNS, str(path))

    df = df.copy()
    df["product_id"] = _normalize_id_series(df["product_id"])
    df["product_name"] = df["product_name"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip()

    df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0.0)
    df["stock"] = pd.to_numeric(df["stock"], errors="coerce").fillna(0).astype(int)
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(0.0)

    df = df.drop_duplicates(subset=["product_id"]).reset_index(drop=True)
    return df


def load_sales(file_path: Union[str, Path] = "data/sales.csv") -> pd.DataFrame:
    """
    Load and clean sales.csv.

    Columns expected:
        order_id, product_id, quantity, order_date, status, sales_price
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Sales file not found: {path}")

    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    _validate_columns(df, SALES_REQUIRED_COLUMNS, str(path))

    df = df.copy()
    df["order_id"] = _normalize_id_series(df["order_id"])
    df["product_id"] = _normalize_id_series(df["product_id"])
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0).astype(int)
    df["sales_price"] = pd.to_numeric(df["sales_price"], errors="coerce").fillna(0.0)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["status"] = df["status"].astype(str).str.strip()

    return df.reset_index(drop=True)


def load_datasets(
    products_path: Union[str, Path] = "data/products.csv",
    sales_path: Union[str, Path] = "data/sales.csv",
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load both products and sales DataFrames."""
    products_df = load_products(products_path)
    sales_df = load_sales(sales_path)
    return products_df, sales_df


def merge_sales_and_products(
    sales_df: pd.DataFrame,
    products_df: pd.DataFrame,
) -> pd.DataFrame:
    """Left-join sales records with product metadata on product_id."""
    return sales_df.merge(products_df, on="product_id", how="left")

