"""Focused tests for the bounded, one-pass FIFO queue."""

import unittest

from queue_structure import Queue


class QueueTests(unittest.TestCase):
    def test_fifo_order_and_size(self):
        queue = Queue(4)
        self.assertTrue(queue.is_empty())
        self.assertEqual(queue.size(), 0)

        queue.enqueue("first")
        queue.enqueue("second")
        self.assertFalse(queue.is_empty())
        self.assertEqual(queue.size(), 2)
        self.assertEqual(queue.dequeue(), "first")
        self.assertEqual(queue.size(), 1)

        queue.enqueue("third")
        self.assertEqual(queue.dequeue(), "second")
        self.assertEqual(queue.dequeue(), "third")
        self.assertTrue(queue.is_empty())
        self.assertEqual(queue.size(), 0)

    def test_dequeue_from_empty_queue_raises(self):
        queue = Queue(1)
        with self.assertRaises(IndexError):
            queue.dequeue()

    def test_capacity_is_positive_integer(self):
        for capacity in (0, -1, 1.5, True):
            with self.subTest(capacity=capacity):
                with self.assertRaises(ValueError):
                    Queue(capacity)

    def test_overflow_is_based_on_total_enqueues(self):
        queue = Queue(2)
        queue.enqueue("first")
        self.assertEqual(queue.dequeue(), "first")
        queue.enqueue("second")
        self.assertEqual(queue.dequeue(), "second")

        self.assertTrue(queue.is_empty())
        with self.assertRaises(OverflowError):
            queue.enqueue("third")
