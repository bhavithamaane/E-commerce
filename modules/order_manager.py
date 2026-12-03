"""
Order management and FIFO pending-order processing using Queue.
"""

from pathlib import Path
from typing import Any, Dict, Optional, Union
import pandas as pd

from modules.queue import Queue


VALID_ORDER_STATUSES = {"Completed", "Pending", "Cancelled"}


class OrderManager:
    """Manage sales orders and process pending orders in FIFO order via Queue."""

    COLUMNS = ["order_id", "product_id", "quantity", "order_date", "status", "sales_price"]

    def __init__(self, sales_df: Optional[pd.DataFrame] = None) -> None:
        if sales_df is None:
            self.sales_df = pd.DataFrame(columns=self.COLUMNS)
        else:
            self.sales_df = sales_df.copy()

        self.pending_queue: Queue[Any] = Queue()
        self.refresh_pending_queue()

    def refresh_pending_queue(self) -> None:
        """Populate the FIFO queue with unique order_ids currently in 'Pending' status."""
        self.pending_queue.clear()
        if self.sales_df.empty:
            return

        pending_mask = (
            self.sales_df["status"].astype(str).str.strip().str.lower() == "pending"
        )
        pending_df = self.sales_df.loc[pending_mask].copy()
        if "order_date" in pending_df.columns:
            pending_df = pending_df.sort_values("order_date", ascending=True)

        seen_orders = set()
        for oid in pending_df["order_id"].tolist():
            if oid not in seen_orders:
                seen_orders.add(oid)
                self.pending_queue.enqueue(oid)

    def get_all_orders(self) -> pd.DataFrame:
        """Return a copy of the sales/orders DataFrame."""
        return self.sales_df.copy()

    def get_orders_by_status(self, status: str) -> pd.DataFrame:
        """Filter orders by status (case-insensitive)."""
        if self.sales_df.empty:
            return self.sales_df.copy()
        target = str(status).strip().lower()
        mask = self.sales_df["status"].astype(str).str.strip().str.lower() == target
        return self.sales_df.loc[mask].reset_index(drop=True)

    def create_order(
        self,
        order_id: Any,
        product_id: Any,
        quantity: int,
        sales_price: float,
        order_date: Optional[Union[str, pd.Timestamp]] = None,
        status: str = "Pending",
    ) -> Dict[str, Any]:
        """Add a new order line item and enqueue if status is Pending."""
        if quantity <= 0:
            raise ValueError("Order quantity must be greater than 0.")
        if sales_price < 0:
            raise ValueError("Sales price cannot be negative.")

        normalized_status = str(status).strip().capitalize()
        if normalized_status not in VALID_ORDER_STATUSES:
            raise ValueError(f"Invalid status '{status}'. Must be one of {VALID_ORDER_STATUSES}.")

        parsed_date = pd.Timestamp.now().normalize() if order_date is None else pd.to_datetime(order_date)

        new_order = {
            "order_id": order_id,
            "product_id": product_id,
            "quantity": int(quantity),
            "order_date": parsed_date,
            "status": normalized_status,
            "sales_price": float(sales_price),
        }

        self.sales_df = pd.concat(
            [self.sales_df, pd.DataFrame([new_order])],
            ignore_index=True,
        )

        if normalized_status == "Pending" and order_id not in self.pending_queue.to_list():
            self.pending_queue.enqueue(order_id)

        return new_order

    def update_order_status(self, order_id: Any, new_status: str) -> bool:
        """Update the status of all line items belonging to order_id."""
        normalized_status = str(new_status).strip().capitalize()
        if normalized_status not in VALID_ORDER_STATUSES:
            raise ValueError(f"Invalid status '{new_status}'. Must be one of {VALID_ORDER_STATUSES}.")

        mask = self.sales_df["order_id"] == order_id
        if not mask.any():
            return False

        self.sales_df.loc[mask, "status"] = normalized_status
        self.refresh_pending_queue()
        return True

    def process_next_pending_order(self, new_status: str = "Completed") -> Optional[Any]:
        """
        Dequeue the oldest pending order_id from the FIFO queue and update its status.
        Returns the processed order_id, or None if the queue is empty.
        """
        if self.pending_queue.is_empty():
            return None

        next_order_id = self.pending_queue.dequeue()
        normalized_status = str(new_status).strip().capitalize()
        if normalized_status not in VALID_ORDER_STATUSES:
            raise ValueError(f"Invalid status '{new_status}'. Must be one of {VALID_ORDER_STATUSES}.")

        mask = self.sales_df["order_id"] == next_order_id
        self.sales_df.loc[mask, "status"] = normalized_status
        return next_order_id

    def get_pending_queue_size(self) -> int:
        """Return the number of pending orders waiting in the queue."""
        return self.pending_queue.size()

    def save_to_csv(self, file_path: Union[str, Path] = "data/sales.csv") -> None:
        """Persist current sales/orders DataFrame to CSV."""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.sales_df.to_csv(path, index=False)