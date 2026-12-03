"""
Matplotlib chart generators for monthly sales, category revenue,
and top 10 selling products. Each function returns a Matplotlib Figure
for direct rendering in Streamlit via st.pyplot(fig).
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from modules.quick_sort import sort_products_by_quantity_sold


def _empty_figure(title: str, message: str = "No data available to display.") -> plt.Figure:
    """Create a clean placeholder figure when input data is empty."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.text(0.5, 0.5, message, ha="center", va="center", fontsize=12, color="#666666")
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.axis("off")
    fig.tight_layout()
    return fig


def plot_monthly_sales(
    monthly_df: pd.DataFrame,
    show_growth_line: bool = True,
) -> plt.Figure:
    """
    Create a monthly completed sales revenue chart with an optional
    Month-over-Month (MoM) growth % overlay line.
    """
    title = "Monthly Completed Sales Revenue"
    if monthly_df.empty:
        return _empty_figure(title)

    fig, ax1 = plt.subplots(figsize=(10, 5))

    months = monthly_df["year_month"].astype(str).tolist()
    revenues = monthly_df["revenue"].to_numpy(dtype=float)
    x = np.arange(len(months))

    bars = ax1.bar(
        x,
        revenues,
        color="#2E86AB",
        alpha=0.85,
        width=0.6,
        label="Revenue",
    )
    ax1.set_xlabel("Month", fontsize=11)
    ax1.set_ylabel("Revenue", fontsize=11, color="#2E86AB")
    ax1.tick_params(axis="y", labelcolor="#2E86AB")
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax1.set_xticks(x)
    ax1.set_xticklabels(months, rotation=45, ha="right", fontsize=9)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    # Annotate bars
    for bar in bars:
        height = bar.get_height()
        if height > 0:
            ax1.annotate(
                f"${height:,.0f}",
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8,
                color="#1B4F72",
            )

    if show_growth_line and "mom_growth_pct" in monthly_df.columns:
        growth = monthly_df["mom_growth_pct"].to_numpy(dtype=float)
        if not np.all(np.isnan(growth)):
            ax2 = ax1.twinx()
            ax2.plot(
                x,
                growth,
                color="#E67E22",
                marker="o",
                linewidth=2,
                label="MoM Growth (%)",
            )
            ax2.axhline(0, color="#888888", linestyle=":", linewidth=1)
            ax2.set_ylabel("MoM Growth (%)", fontsize=11, color="#E67E22")
            ax2.tick_params(axis="y", labelcolor="#E67E22")

            lines1, labels1 = ax1.get_legend_handles_labels()
            lines2, labels2 = ax2.get_legend_handles_labels()
            ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=True)
        else:
            ax1.legend(loc="upper left", frameon=True)
    else:
        ax1.legend(loc="upper left", frameon=True)

    ax1.set_title(title, fontsize=14, fontweight="bold", pad=14)
    fig.tight_layout()
    return fig


def plot_category_revenue(
    category_df: pd.DataFrame,
    chart_type: str = "bar",
) -> plt.Figure:
    """
    Create a category-wise completed revenue chart.

    Args:
        category_df: Output from calculations.calculate_category_revenue.
        chart_type: 'bar' for horizontal bar chart (default) or 'pie' for donut/pie chart.
    """
    title = "Category-Wise Completed Revenue"
    if category_df.empty:
        return _empty_figure(title)

    sorted_df = category_df.sort_values("total_revenue", ascending=True).reset_index(drop=True)
    categories = sorted_df["category"].astype(str).tolist()
    revenues = sorted_df["total_revenue"].to_numpy(dtype=float)

    if chart_type.lower() == "pie":
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = plt.cm.Set3(np.linspace(0, 1, len(categories)))
        wedges, texts, autotexts = ax.pie(
            revenues,
            labels=categories,
            autopct="%1.1f%%",
            startangle=140,
            colors=colors,
            pctdistance=0.8,
            wedgeprops={"edgecolor": "white", "linewidth": 1.5},
        )
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_fontweight("bold")
        ax.set_title(title, fontsize=14, fontweight="bold", pad=14)
        ax.axis("equal")
        fig.tight_layout()
        return fig

    # Default horizontal bar chart
    fig, ax = plt.subplots(figsize=(9, max(4, len(categories) * 0.6)))
    colors = plt.cm.Blues(np.linspace(0.45, 0.85, len(categories)))
    bars = ax.barh(categories, revenues, color=colors, height=0.6)

    ax.set_xlabel("Completed Revenue", fontsize=11)
    ax.set_ylabel("Category", fontsize=11)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    max_rev = np.max(revenues) if len(revenues) > 0 else 0
    ax.set_xlim(0, max_rev * 1.18 if max_rev > 0 else 1)

    for bar in bars:
        width = bar.get_width()
        ax.annotate(
            f"${width:,.0f}",
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(5, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=9,
            color="#222222",
        )

    ax.set_title(title, fontsize=14, fontweight="bold", pad=14)
    fig.tight_layout()
    return fig


def plot_top_selling_products(
    product_summary_df: pd.DataFrame,
    top_n: int = 10,
) -> plt.Figure:
    """
    Create a horizontal bar chart of the top N (default 10) selling products
    ranked by completed quantity sold using manual Quick Sort.
    """
    title = f"Top {top_n} Selling Products (by Quantity Sold)"
    if product_summary_df.empty:
        return _empty_figure(title)

    sorted_df = sort_products_by_quantity_sold(
        product_summary_df,
        quantity_col="quantity_sold",
        descending=True,
    )
    top_df = sorted_df[sorted_df["quantity_sold"] > 0].head(top_n)

    if top_df.empty:
        return _empty_figure(title, "No completed product sales found.")

    # Reverse order so rank #1 appears at the top of the horizontal bar chart
    plot_df = top_df.iloc[::-1].reset_index(drop=True)
    names = plot_df["product_name"].astype(str).tolist()
    quantities = plot_df["quantity_sold"].to_numpy(dtype=int)

    fig, ax = plt.subplots(figsize=(10, max(5, len(names) * 0.55)))
    colors = plt.cm.viridis(np.linspace(0.35, 0.85, len(names)))
    bars = ax.barh(names, quantities, color=colors, height=0.65)

    ax.set_xlabel("Quantity Sold", fontsize=11)
    ax.set_ylabel("Product", fontsize=11)
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    max_qty = int(np.max(quantities)) if len(quantities) > 0 else 0
    ax.set_xlim(0, max_qty * 1.15 if max_qty > 0 else 1)

    for bar in bars:
        width = int(bar.get_width())
        ax.annotate(
            f"{width:,}",
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(5, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#222222",
        )

    ax.set_title(title, fontsize=14, fontweight="bold", pad=14)
    fig.tight_layout()
    return fig