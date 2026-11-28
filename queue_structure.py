"""Member 2 — bounded, one-pass FIFO queue; see guide §5."""


class Queue:
    """Fixed capacity; rear points to next unused slot; no slot reuse."""

    def __init__(self, capacity):
        """Allocate queue of positive capacity or raise ValueError."""
        raise NotImplementedError("M2: implement queue initialization")

    def enqueue(self, item):
        """Append at rear; raise OverflowError when total capacity exhausted."""
        raise NotImplementedError("M2: implement enqueue")

    def dequeue(self):
        """Return front item; raise IndexError when empty."""
        raise NotImplementedError("M2: implement dequeue")

    def is_empty(self):
        """Return whether queue has no pending elements."""
        raise NotImplementedError("M2: implement is_empty")

    def size(self):
        """Return pending item count."""
        raise NotImplementedError("M2: implement size")
