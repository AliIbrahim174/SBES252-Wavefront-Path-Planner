"""Member 2 — bounded, one-pass FIFO queue; see guide §5."""


class Queue:
    """Fixed capacity; rear points to next unused slot; no slot reuse."""

    def __init__(self, capacity):
        """Allocate queue of positive capacity or raise ValueError."""
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        self._items = [None] * capacity
        self._front = 0
        self._rear = 0

    def enqueue(self, item):
        """Append at rear; raise OverflowError when total capacity exhausted."""
        if self._rear >= len(self._items):
            raise OverflowError("queue capacity exhausted")
        self._items[self._rear] = item
        self._rear += 1

    def dequeue(self):
        """Return front item; raise IndexError when empty."""
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        item = self._items[self._front]
        self._items[self._front] = None
        self._front += 1
        return item

    def is_empty(self):
        """Return whether queue has no pending elements."""
        return self._front == self._rear

    def size(self):
        """Return pending item count."""
        return self._rear - self._front
