"""
Manual Quick Sort implementation for sorting products based on quantity sold.
"""

from typing import Any, Dict, List
import pandas as pd


def quick_sort_by_quantity(
    records: List[Dict[str, Any]],
    quantity_key: str = "quantity_sold",
    descending: bool = True,
) -> List[Dict[str, Any]]:
    """
    Manually sort a list of product/sales dictionaries using Quick Sort
    based on quantity sold (3-way partitioning around a middle pivot).

    Args:
        records: List of dictionaries containing the quantity field.
        quantity_key: Dictionary key representing quantity sold.
        descending: If True, sorts highest quantity sold first.

    Returns:
        New sorted list of dictionaries.
    """
    if len(records) <= 1:
        return list(records)

    pivot_index = len(records) // 2
    pivot_value = records[pivot_index].get(quantity_key, 0)

    left: List[Dict[str, Any]] = []
    middle: List[Dict[str, Any]] = []
    right: List[Dict[str, Any]] = []

    for item in records:
        val = item.get(quantity_key, 0)
        if val == pivot_value:
            middle.append(item)
        elif descending:
            if val > pivot_value:
                left.append(item)
            else:
                right.append(item)
        else:
            if val < pivot_value:
                left.append(item)
            else:
                right.append(item)

    return (
        quick_sort_by_quantity(left, quantity_key=quantity_key, descending=descending)
        + middle
        + quick_sort_by_quantity(right, quantity_key=quantity_key, descending=descending)
    )


def sort_products_by_quantity_sold(
    product_summary_df: pd.DataFrame,
    quantity_col: str = "quantity_sold",
    descending: bool = True,
) -> pd.DataFrame:
    """
    Sort a DataFrame of product sales summaries by quantity sold using manual Quick Sort.

    Args:
        product_summary_df: DataFrame containing a quantity column (e.g. 'quantity_sold').
        quantity_col: Name of the quantity column to sort by.
        descending: Sort descending (highest first) when True.

    Returns:
        Sorted pandas DataFrame with reset index.
    """
    if product_summary_df.empty:
        return product_summary_df.copy()

    if quantity_col not in product_summary_df.columns:
        raise ValueError(f"Column '{quantity_col}' not found in DataFrame.")

    records = product_summary_df.to_dict(orient="records")
    sorted_records = quick_sort_by_quantity(
        records,
        quantity_key=quantity_col,
        descending=descending,
    )
    return pd.DataFrame(sorted_records).reset_index(drop=True)