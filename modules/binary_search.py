"""
Manual Binary Search implementation for locating products by product_id.
"""

from typing import Any, Dict, List, Optional, Union
import pandas as pd


def _coerce_comparable(value: Any, reference: Any) -> Any:
    """
    Ensure target_product_id matches the type of stored product_id values
    when comparing in binary search (e.g., '101' vs 101).
    """
    if isinstance(reference, (int,)) and not isinstance(value, int):
        try:
            return int(str(value).strip())
        except (ValueError, TypeError):
            return str(value).strip()
    if isinstance(reference, str) and not isinstance(value, str):
        return str(value).strip()
    return value


def _sort_key(record: Dict[str, Any]) -> Any:
    """Sorting key helper for product_id."""
    return record["product_id"]


def binary_search_product_index(
    sorted_records: List[Dict[str, Any]],
    target_product_id: Any,
) -> int:
    """
    Manually perform Binary Search on a list of product dicts sorted by product_id.

    Args:
        sorted_records: List of product dictionaries sorted ascending by 'product_id'.
        target_product_id: The product_id to search for.

    Returns:
        Index of the matching record in sorted_records, or -1 if not found.
    """
    if not sorted_records:
        return -1

    target = _coerce_comparable(target_product_id, sorted_records[0]["product_id"])

    low = 0
    high = len(sorted_records) - 1

    while low <= high:
        mid = low + (high - low) // 2
        mid_id = sorted_records[mid]["product_id"]

        # Fallback string comparison if mixed types occur
        if type(mid_id) is not type(target):
            mid_cmp = str(mid_id)
            target_cmp = str(target)
        else:
            mid_cmp = mid_id
            target_cmp = target

        if mid_cmp == target_cmp:
            return mid
        elif mid_cmp < target_cmp:
            low = mid + 1
        else:
            high = mid - 1

    return -1


def binary_search_product(
    products_data: Union[pd.DataFrame, List[Dict[str, Any]]],
    target_product_id: Any,
    is_sorted: bool = False,
) -> Optional[Dict[str, Any]]:
    """
    Search for a product by product_id using manual Binary Search.

    Args:
        products_data: Products DataFrame or list of product dicts.
        target_product_id: Target product_id to look up.
        is_sorted: Set to True if products_data is already sorted ascending by product_id.

    Returns:
        Matching product dictionary if found, else None.
    """
    if isinstance(products_data, pd.DataFrame):
        if products_data.empty:
            return None
        records = products_data.to_dict(orient="records")
    else:
        if not products_data:
            return None
        records = list(products_data)

    if not is_sorted:
        try:
            records = sorted(records, key=_sort_key)
        except TypeError:
            records = sorted(records, key=lambda r: str(r["product_id"]))

    idx = binary_search_product_index(records, target_product_id)
    return records[idx] if idx != -1 else None