"""
Product recommendation engine based on category and popularity
(completed quantity sold and product rating).
"""

from typing import Any
import numpy as np
import pandas as pd

from modules.binary_search import binary_search_product
from modules.calculations import calculate_product_sales_summary
from modules.quick_sort import sort_products_by_quantity_sold


def compute_popularity_table(
    products_df: pd.DataFrame,
    sales_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Build a product summary table enriched with a popularity_score.
    Popularity combines normalized completed quantity_sold (70%) and rating (30%).
    """
    summary = calculate_product_sales_summary(sales_df, products_df)
    if summary.empty:
        summary["popularity_score"] = pd.Series(dtype=float)
        return summary

    qty = summary["quantity_sold"].to_numpy(dtype=float)
    rating = summary["rating"].to_numpy(dtype=float)

    max_qty = np.max(qty) if np.max(qty) > 0 else 1.0
    max_rating = np.max(rating) if np.max(rating) > 0 else 5.0

    norm_qty = qty / max_qty
    norm_rating = rating / max_rating

    summary["popularity_score"] = np.round((0.7 * norm_qty) + (0.3 * norm_rating), 4)
    return summary


def recommend_products_by_category(
    products_df: pd.DataFrame,
    sales_df: pd.DataFrame,
    category: str,
    top_n: int = 5,
    exclude_out_of_stock: bool = True,
) -> pd.DataFrame:
    """
    Recommend top N popular products within a specified category.
    """
    popularity_df = compute_popularity_table(products_df, sales_df)
    if popularity_df.empty:
        return popularity_df

    target_cat = str(category).strip().lower()
    filtered = popularity_df[
        popularity_df["category"].astype(str).str.strip().str.lower() == target_cat
    ].copy()

    if exclude_out_of_stock:
        filtered = filtered[filtered["stock"] > 0]

    if filtered.empty:
        return filtered

    # Primary ranking by popularity_score & rating, reinforced with quick sort by quantity_sold
    filtered = sort_products_by_quantity_sold(
        filtered, quantity_col="quantity_sold", descending=True
    )
    filtered = filtered.sort_values(
        by=["popularity_score", "quantity_sold", "rating"],
        ascending=[False, False, False],
    ).reset_index(drop=True)

    return filtered.head(top_n)


def recommend_products_by_product_id(
    products_df: pd.DataFrame,
    sales_df: pd.DataFrame,
    product_id: Any,
    top_n: int = 5,
    exclude_out_of_stock: bool = True,
) -> pd.DataFrame:
    """
    Recommend top N popular products in the same category as the given product_id.
    Uses manual Binary Search to resolve the target product.
    """
    target_product = binary_search_product(products_df, product_id)
    if target_product is None:
        return pd.DataFrame(
            columns=[
                "product_id",
                "product_name",
                "category",
                "price",
                "stock",
                "rating",
                "quantity_sold",
                "total_revenue",
                "popularity_score",
            ]
        )

    popularity_df = compute_popularity_table(products_df, sales_df)
    target_category = str(target_product["category"]).strip().lower()
    resolved_id = target_product["product_id"]

    candidates = popularity_df[
        (popularity_df["category"].astype(str).str.strip().str.lower() == target_category)
        & (popularity_df["product_id"] != resolved_id)
    ].copy()

    if exclude_out_of_stock:
        candidates = candidates[candidates["stock"] > 0]

    if candidates.empty:
        return candidates

    candidates = candidates.sort_values(
        by=["popularity_score", "quantity_sold", "rating"],
        ascending=[False, False, False],
    ).reset_index(drop=True)

    return candidates.head(top_n)


def get_top_popular_products(
    products_df: pd.DataFrame,
    sales_df: pd.DataFrame,
    top_n: int = 10,
    exclude_out_of_stock: bool = False,
) -> pd.DataFrame:
    """
    Return top N overall popular products ranked via manual Quick Sort on quantity_sold.
    """
    popularity_df = compute_popularity_table(products_df, sales_df)
    if popularity_df.empty:
        return popularity_df

    if exclude_out_of_stock:
        popularity_df = popularity_df[popularity_df["stock"] > 0]

    sorted_df = sort_products_by_quantity_sold(
        popularity_df, quantity_col="quantity_sold", descending=True
    )
    return sorted_df.head(top_n).reset_index(drop=True)