"""
Manual Stack (LIFO) implementation for undo operations and action history tracking.
"""

from typing import Any, Generic, List, Optional, TypeVar

T = TypeVar("T")


class Stack(Generic[T]):
    """Last-In, First-Out (LIFO) stack data structure."""

    def __init__(self, max_size: Optional[int] = None) -> None:
        self._items: List[T] = []
        self.max_size = max_size

    def push(self, item: T) -> None:
        """Push an item onto the top of the stack."""
        if self.max_size is not None and len(self._items) >= self.max_size:
            # Drop oldest item if capacity is capped
            self._items.pop(0)
        self._items.append(item)

    def pop(self) -> T:
        """Remove and return the top item from the stack."""
        if self.is_empty():
            raise IndexError("Cannot pop from an empty stack.")
        return self._items.pop()

    def peek(self) -> Optional[T]:
        """Return the top item without removing it, or None if empty."""
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True if the stack contains no items."""
        return len(self._items) == 0

    def size(self) -> int:
        """Return the number of items currently in the stack."""
        return len(self._items)

    def clear(self) -> None:
        """Remove all items from the stack."""
        self._items.clear()

    def to_list(self) -> List[T]:
        """Return a shallow copy of stack items (bottom to top)."""
        return list(self._items)

    def __len__(self) -> int:
        return self.size()

    def __repr__(self) -> str:
        return f"Stack({self._items!r})"