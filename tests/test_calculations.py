"""
Unit tests for revenue, AOV, monthly growth, and aggregation calculations.
"""

import unittest
import pandas as pd

from modules.calculation import (
    calculate_average_order_value,
    calculate_category_revenue,
    calculate_monthly_sales_growth,
    calculate_product_sales_summary,
    calculate_total_completed_revenue,
    get_completed_sales,
)


class TestCalculations(unittest.TestCase):
    def setUp(self) -> None:
        self.products_df = pd.DataFrame(
            [
                {"product_id": 1, "product_name": "Laptop", "category": "Electronics", "price": 1000.0, "stock": 10, "rating": 4.8},
                {"product_id": 2, "product_name": "Mouse", "category": "Electronics", "price": 25.0, "stock": 50, "rating": 4.5},
                {"product_id": 3, "product_name": "Desk Chair", "category": "Furniture", "price": 200.0, "stock": 15, "rating": 4.2},
            ]
        )

        self.sales_df = pd.DataFrame(
            [
                # Order 101: 1000*1 + 25*2 = 1050 (Completed)
                {"order_id": 101, "product_id": 1, "quantity": 1, "order_date": pd.Timestamp("2026-01-10"), "status": "Completed", "sales_price": 1000.0},
                {"order_id": 101, "product_id": 2, "quantity": 2, "order_date": pd.Timestamp("2026-01-10"), "status": "Completed", "sales_price": 25.0},
                # Order 102: 200*2 = 400 (Completed) -> Feb
                {"order_id": 102, "product_id": 3, "quantity": 2, "order_date": pd.Timestamp("2026-02-15"), "status": "Completed", "sales_price": 200.0},
                # Order 103: Pending (must be excluded)
                {"order_id": 103, "product_id": 1, "quantity": 5, "order_date": pd.Timestamp("2026-02-20"), "status": "Pending", "sales_price": 1000.0},
                # Order 104: Cancelled (must be excluded)
                {"order_id": 104, "product_id": 3, "quantity": 3, "order_date": pd.Timestamp("2026-02-22"), "status": "Cancelled", "sales_price": 200.0},
            ]
        )

    def test_excludes_pending_and_cancelled(self) -> None:
        completed = get_completed_sales(self.sales_df)
        self.assertEqual(len(completed), 3)
        self.assertNotIn("Pending", completed["status"].values)
        self.assertNotIn("Cancelled", completed["status"].values)

    def test_total_completed_revenue(self) -> None:
        total = calculate_total_completed_revenue(self.sales_df)
        self.assertAlmostEqual(total, 1450.0)

    def test_average_order_value(self) -> None:
        # 2 unique completed orders: 1050 and 400 -> avg = 725.0
        aov = calculate_average_order_value(self.sales_df)
        self.assertAlmostEqual(aov, 725.0)

    def test_empty_sales_aov_and_revenue(self) -> None:
        empty_sales = self.sales_df.iloc[0:0]
        self.assertEqual(calculate_total_completed_revenue(empty_sales), 0.0)
        self.assertEqual(calculate_average_order_value(empty_sales), 0.0)

    def test_monthly_sales_growth(self) -> None:
        monthly = calculate_monthly_sales_growth(self.sales_df)
        self.assertEqual(len(monthly), 2)
        self.assertEqual(monthly.iloc[0]["year_month"], "2026-01")
        self.assertAlmostEqual(monthly.iloc[0]["revenue"], 1050.0)
        self.assertTrue(pd.isna(monthly.iloc[0]["mom_growth_pct"]))

        # Feb revenue = 400 vs Jan 1050 -> ((400 - 1050) / 1050) * 100 = -61.90%
        self.assertEqual(monthly.iloc[1]["year_month"], "2026-02")
        self.assertAlmostEqual(monthly.iloc[1]["revenue"], 400.0)
        self.assertAlmostEqual(monthly.iloc[1]["mom_growth_pct"], -61.90, places=2)

    def test_category_revenue(self) -> None:
        cat_df = calculate_category_revenue(self.sales_df, self.products_df)
        elec_rev = cat_df.loc[cat_df["category"] == "Electronics", "total_revenue"].iloc[0]
        furn_rev = cat_df.loc[cat_df["category"] == "Furniture", "total_revenue"].iloc[0]
        self.assertAlmostEqual(elec_rev, 1050.0)
        self.assertAlmostEqual(furn_rev, 400.0)

    def test_product_sales_summary(self) -> None:
        summary = calculate_product_sales_summary(self.sales_df, self.products_df)
        mouse_qty = summary.loc[summary["product_id"] == 2, "quantity_sold"].iloc[0]
        self.assertEqual(mouse_qty, 2)


if __name__ == "__main__":
    unittest.main()