"""
Unit tests for manual Binary Search, manual Quick Sort, Stack, Queue,
and category/popularity-based product recommendations.
"""

import unittest
import pandas as pd

from modules.binary_search import binary_search_product, binary_search_product_index
from modules.quick_sort import quick_sort_by_quantity, sort_products_by_quantity_sold
from modules.stack import Stack
from modules.queue import Queue
from modules.recommendation import (
    recommend_products_by_category,
    recommend_products_by_product_id,
)


class TestAlgorithms(unittest.TestCase):
    def setUp(self) -> None:
        self.products_df = pd.DataFrame(
            [
                {"product_id": 103, "product_name": "Headphones", "category": "Electronics", "price": 150.0, "stock": 20, "rating": 4.6},
                {"product_id": 101, "product_name": "Laptop", "category": "Electronics", "price": 1000.0, "stock": 5, "rating": 4.9},
                {"product_id": 104, "product_name": "Webcam", "category": "Electronics", "price": 80.0, "stock": 0, "rating": 4.1},
                {"product_id": 102, "product_name": "Desk", "category": "Furniture", "price": 300.0, "stock": 8, "rating": 4.4},
                {"product_id": 105, "product_name": "Keyboard", "category": "Electronics", "price": 90.0, "stock": 12, "rating": 4.7},
            ]
        )

        self.sales_df = pd.DataFrame(
            [
                {"order_id": 1, "product_id": 101, "quantity": 3, "order_date": pd.Timestamp("2026-01-05"), "status": "Completed", "sales_price": 1000.0},
                {"order_id": 2, "product_id": 103, "quantity": 10, "order_date": pd.Timestamp("2026-01-06"), "status": "Completed", "sales_price": 150.0},
                {"order_id": 3, "product_id": 105, "quantity": 6, "order_date": pd.Timestamp("2026-01-07"), "status": "Completed", "sales_price": 90.0},
                {"order_id": 4, "product_id": 104, "quantity": 25, "order_date": pd.Timestamp("2026-01-08"), "status": "Pending", "sales_price": 80.0},
            ]
        )

    def test_binary_search_found_and_not_found(self) -> None:
        found = binary_search_product(self.products_df, 103)
        self.assertIsNotNone(found)
        self.assertEqual(found["product_name"], "Headphones")

        missing = binary_search_product(self.products_df, 999)
        self.assertIsNone(missing)

    def test_binary_search_index_sorted(self) -> None:
        sorted_records = [
            {"product_id": 10, "name": "A"},
            {"product_id": 20, "name": "B"},
            {"product_id": 30, "name": "C"},
        ]
        self.assertEqual(binary_search_product_index(sorted_records, 20), 1)
        self.assertEqual(binary_search_product_index(sorted_records, 99), -1)

    def test_quick_sort_by_quantity(self) -> None:
        items = [
            {"product_id": 1, "quantity_sold": 5},
            {"product_id": 2, "quantity_sold": 20},
            {"product_id": 3, "quantity_sold": 5},
            {"product_id": 4, "quantity_sold": 12},
        ]
        desc = quick_sort_by_quantity(items, descending=True)
        self.assertEqual([x["quantity_sold"] for x in desc], [20, 12, 5, 5])

        asc = quick_sort_by_quantity(items, descending=False)
        self.assertEqual([x["quantity_sold"] for x in asc], [5, 5, 12, 20])

    def test_sort_products_dataframe_quick_sort(self) -> None:
        df = pd.DataFrame(
            [
                {"product_name": "A", "quantity_sold": 4},
                {"product_name": "B", "quantity_sold": 15},
                {"product_name": "C", "quantity_sold": 9},
            ]
        )
        sorted_df = sort_products_by_quantity_sold(df)
        self.assertEqual(sorted_df["product_name"].tolist(), ["B", "C", "A"])

    def test_stack_lifo(self) -> None:
        s: Stack[str] = Stack()
        self.assertTrue(s.is_empty())
        s.push("first")
        s.push("second")
        self.assertEqual(s.peek(), "second")
        self.assertEqual(s.pop(), "second")
        self.assertEqual(s.pop(), "first")
        with self.assertRaises(IndexError):
            s.pop()

    def test_queue_fifo(self) -> None:
        q: Queue[int] = Queue()
        self.assertTrue(q.is_empty())
        q.enqueue(101)
        q.enqueue(102)
        self.assertEqual(q.peek(), 101)
        self.assertEqual(q.dequeue(), 101)
        self.assertEqual(q.dequeue(), 102)
        with self.assertRaises(IndexError):
            q.dequeue()

    def test_recommendations_by_product_and_category(self) -> None:
        recs = recommend_products_by_product_id(
            self.products_df,
            self.sales_df,
            product_id=101,
            top_n=3,
            exclude_out_of_stock=True,
        )
        # Should exclude target product 101, Furniture product 102, and out-of-stock 104
        rec_ids = recs["product_id"].tolist()
        self.assertNotIn(101, rec_ids)
        self.assertNotIn(102, rec_ids)
        self.assertNotIn(104, rec_ids)
        self.assertEqual(rec_ids[0], 103)  # Headphones has highest completed qty (10)

        cat_recs = recommend_products_by_category(
            self.products_df,
            self.sales_df,
            category="Electronics",
            top_n=2,
            exclude_out_of_stock=True,
        )
        self.assertEqual(len(cat_recs), 2)


if __name__ == "__main__":
    unittest.main()