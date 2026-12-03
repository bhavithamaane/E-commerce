"""
Core e-commerce KPI calculations, completed-order filtering,
monthly growth analysis, and category/product revenue aggregations.
"""

from typing import Dict, Optional
import numpy as np
import pandas as pd


EXCLUDED_STATUSES = {"pending", "cancelled"}


def get_completed_sales(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Filter out Pending and Cancelled orders and compute line-item revenue.
    Line revenue is calculated as quantity * sales_price.
    """
    if sales_df.empty:
        df = sales_df.copy()
        df["revenue"] = pd.Series(dtype=float)
        return df

    status_normalized = sales_df["status"].astype(str).str.strip().str.lower()
    completed_df = sales_df.loc[~status_normalized.isin(EXCLUDED_STATUSES)].copy()
    completed_df["revenue"] = (
        completed_df["quantity"].to_numpy(dtype=float)
        * completed_df["sales_price"].to_numpy(dtype=float)
    )
    return completed_df


def calculate_total_completed_revenue(sales_df: pd.DataFrame) -> float:
    """Calculate total revenue excluding Pending and Cancelled orders."""
    completed_df = get_completed_sales(sales_df)
    if completed_df.empty:
        return 0.0
    return float(np.sum(completed_df["revenue"].to_numpy(dtype=float)))


def calculate_average_order_value(sales_df: pd.DataFrame) -> float:
    """
    Calculate Average Order Value (AOV) across unique completed orders.
    AOV = Total Completed Revenue / Number of Unique Completed Orders.
    """
    completed_df = get_completed_sales(sales_df)
    if completed_df.empty:
        return 0.0

    order_totals = completed_df.groupby("order_id", as_index=False)["revenue"].sum()
    if order_totals.empty:
        return 0.0

    return float(np.mean(order_totals["revenue"].to_numpy(dtype=float)))


def calculate_monthly_sales_growth(sales_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate completed revenue by month and compute Month-over-Month (MoM) sales growth %.

    Returns:
        DataFrame with columns:
            year_month, revenue, orders_count, units_sold, mom_growth_pct
    """
    columns = ["year_month", "revenue", "orders_count", "units_sold", "mom_growth_pct"]
    completed_df = get_completed_sales(sales_df)
    completed_df = completed_df.dropna(subset=["order_date"])

    if completed_df.empty:
        return pd.DataFrame(columns=columns)

    completed_df["period"] = completed_df["order_date"].dt.to_period("M")

    monthly = (
        completed_df.groupby("period", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders_count=("order_id", "nunique"),
            units_sold=("quantity", "sum"),
        )
        .sort_values("period")
    )

    # Reindex to include any zero-sales months between min and max period
    full_range = pd.period_range(
        start=monthly["period"].min(),
        end=monthly["period"].max(),
        freq="M",
    )
    monthly = (
        monthly.set_index("period")
        .reindex(full_range, fill_value=0)
        .rename_axis("period")
        .reset_index()
    )

    revenues = monthly["revenue"].to_numpy(dtype=float)
    prev_revenues = np.roll(revenues, 1)
    prev_revenues[0] = np.nan

    mom_growth = np.where(
        (np.isnan(prev_revenues)) | (prev_revenues == 0),
        np.nan,
        ((revenues - prev_revenues) / prev_revenues) * 100.0,
    )

    monthly["mom_growth_pct"] = np.round(mom_growth, 2)
    monthly["year_month"] = monthly["period"].astype(str)

    return monthly[columns]


def get_latest_monthly_growth(monthly_df: pd.DataFrame) -> Optional[float]:
    """Return the most recent valid month-over-month growth percentage."""
    if monthly_df.empty or "mom_growth_pct" not in monthly_df.columns:
        return None
    valid_growth = monthly_df["mom_growth_pct"].dropna()
    if valid_growth.empty:
        return None
    return float(valid_growth.iloc[-1])


def calculate_category_revenue(
    sales_df: pd.DataFrame,
    products_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Calculate completed revenue, units sold, order count, and revenue share % per category.
    """
    columns = ["category", "total_revenue", "units_sold", "order_count", "revenue_share_pct"]
    completed_df = get_completed_sales(sales_df)
    if completed_df.empty or products_df.empty:
        return pd.DataFrame(columns=columns)

    merged = completed_df.merge(
        products_df[["product_id", "category"]],
        on="product_id",
        how="left",
    )
    merged["category"] = merged["category"].fillna("Uncategorized")

    category_df = (
        merged.groupby("category", as_index=False)
        .agg(
            total_revenue=("revenue", "sum"),
            units_sold=("quantity", "sum"),
            order_count=("order_id", "nunique"),
        )
        .sort_values("total_revenue", ascending=False)
        .reset_index(drop=True)
    )

    total_rev = float(np.sum(category_df["total_revenue"].to_numpy(dtype=float)))
    if total_rev > 0:
        category_df["revenue_share_pct"] = np.round(
            (category_df["total_revenue"] / total_rev) * 100.0, 2
        )
    else:
        category_df["revenue_share_pct"] = 0.0

    return category_df[columns]


def calculate_product_sales_summary(
    sales_df: pd.DataFrame,
    products_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Merge product catalog with completed quantity sold and completed revenue per product.
    Products with no completed sales receive 0 for quantity_sold and 0.0 for total_revenue.
    """
    if products_df.empty:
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
            ]
        )

    completed_df = get_completed_sales(sales_df)

    if completed_df.empty:
        summary = products_df.copy()
        summary["quantity_sold"] = 0
        summary["total_revenue"] = 0.0
        return summary

    agg_sales = completed_df.groupby("product_id", as_index=False).agg(
        quantity_sold=("quantity", "sum"),
        total_revenue=("revenue", "sum"),
    )

    summary = products_df.merge(agg_sales, on="product_id", how="left")
    summary["quantity_sold"] = summary["quantity_sold"].fillna(0).astype(int)
    summary["total_revenue"] = summary["total_revenue"].fillna(0.0).astype(float)
    return summary


def get_kpi_summary(sales_df: pd.DataFrame) -> Dict[str, Optional[float]]:
    """Return all top-level KPI metrics in a single dictionary for dashboard cards."""
    completed_df = get_completed_sales(sales_df)
    monthly_df = calculate_monthly_sales_growth(sales_df)

    total_revenue = calculate_total_completed_revenue(sales_df)
    aov = calculate_average_order_value(sales_df)
    total_orders = int(completed_df["order_id"].nunique()) if not completed_df.empty else 0
    total_units = int(np.sum(completed_df["quantity"].to_numpy(dtype=int))) if not completed_df.empty else 0
    latest_growth = get_latest_monthly_growth(monthly_df)

    return {
        "total_completed_revenue": round(total_revenue, 2),
        "average_order_value": round(aov, 2),
        "total_completed_orders": total_orders,
        "total_units_sold": total_units,
        "latest_monthly_growth_pct": latest_growth,
    }