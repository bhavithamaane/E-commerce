"""
Manual Queue (FIFO) implementation for order fulfillment and pending-order processing.
"""

from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class Queue(Generic[T]):
    """First-In, First-Out (FIFO) queue data structure."""

    def __init__(self) -> None:
        self._items: List[T] = []

    def enqueue(self, item: T) -> None:
        """Add an item to the back of the queue."""
        self._items.append(item)

    def dequeue(self) -> T:
        """Remove and return the item at the front of the queue."""
        if self.is_empty():
            raise IndexError("Cannot dequeue from an empty queue.")
        return self._items.pop(0)

    def peek(self) -> Optional[T]:
        """Return the front item without removing it, or None if empty."""
        if self.is_empty():
            return None
        return self._items[0]

    def is_empty(self) -> bool:
        """Return True if the queue contains no items."""
        return len(self._items) == 0

    def size(self) -> int:
        """Return the number of items currently in the queue."""
        return len(self._items)

    def clear(self) -> None:
        """Remove all items from the queue."""
        self._items.clear()

    def to_list(self) -> List[T]:
        """Return a shallow copy of queue items (front to back)."""
        return list(self._items)

    def __len__(self) -> int:
        return self.size()

    def __repr__(self) -> str:
        return f"Queue({self._items!r})"