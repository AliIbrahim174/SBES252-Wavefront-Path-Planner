"""Member 3 — tests for the independent value map validator."""
import copy
from pathlib import Path
import unittest

import numpy as np

from value_map_validation import validate_value_map

DATA = Path(__file__).resolve().parents[1] / 'data'


def read_map(name):
    return [[int(cell) for cell in line.split()] for line in (DATA / name).read_text().splitlines()]


# One corridor, an obstacle wall, and a region cut off from the goal.
GRID = [[2, 0, 0, 1, 0, 0]]
VALUES = [[2, 3, 4, 1, 0, 0]]


class ValidMapTests(unittest.TestCase):
    def test_hand_checked_maps(self):
        cases = {
            'corridor and cut region': (GRID, VALUES),
            'single goal': ([[2]], [[2]]),
            'open 3x3': ([[2, 0, 0], [0, 0, 0], [0, 0, 0]], [[2, 3, 4], [3, 3, 4], [4, 4, 4]]),
            'corner crossing': ([[2, 1], [1, 0]], [[2, 1], [1, 3]]),
            'unreachable': ([[2, 1, 0], [1, 1, 1], [0, 1, 0]], [[2, 1, 0], [1, 1, 1], [0, 1, 0]]),
            'long corridor': ([[2] + [0] * 399], [list(range(2, 402))]),
        }
        for name, (grid, values) in cases.items():
            with self.subTest(name):
                self.assertTrue(validate_value_map(grid, values))

    def test_small_reference_map(self):
        self.assertTrue(validate_value_map(read_map('example_map.txt'),
                                           read_map('expected_small_value_map.txt')))

    def test_numpy_grid_and_inputs_unchanged(self):
        grid = np.array(GRID, dtype=np.uint8)
        values = copy.deepcopy(VALUES)
        self.assertTrue(validate_value_map(grid, values))
        self.assertEqual(grid.tolist(), GRID)
        self.assertEqual(values, VALUES)


class CorruptedMapTests(unittest.TestCase):
    def assert_rejected(self, cases, grid=GRID):
        for name, values in cases.items():
            with self.subTest(name):
                self.assertFalse(validate_value_map(grid, values))

    def test_wrong_shape_or_container(self):
        self.assert_rejected({
            'missing column': [[2, 3, 4, 1, 0]],
            'extra column': [[2, 3, 4, 1, 0, 0, 0]],
            'extra row': VALUES + VALUES,
            'empty': [],
            'flat': [2, 3, 4, 1, 0, 0],
            'none': None,
            'numpy output': np.array(VALUES),
        })

    def test_wrong_types(self):
        self.assert_rejected({
            'float': [[2, 3.0, 4, 1, 0, 0]],
            'bool obstacle': [[2, 3, 4, True, 0, 0]],
            'numpy int': [[2, np.int64(3), 4, 1, 0, 0]],
            'string': [[2, '3', 4, 1, 0, 0]],
        })

    def test_changed_original_cells(self):
        self.assert_rejected({
            'obstacle removed': [[2, 3, 4, 0, 0, 0]],
            'obstacle labelled': [[2, 3, 4, 5, 0, 0]],
            'goal changed': [[3, 3, 4, 1, 0, 0]],
            'extra goal': [[2, 2, 3, 1, 0, 0]],
            'free became obstacle': [[2, 3, 4, 1, 1, 0]],
            'negative': [[2, 3, 4, 1, -1, 0]],
        })

    def test_wrong_distances(self):
        self.assert_rejected({
            'overestimate': [[2, 3, 5, 1, 0, 0]],
            'underestimate': [[2, 3, 3, 1, 0, 0]],
            'false unreachable': [[2, 3, 0, 1, 0, 0]],
            'nothing propagated': [[2, 0, 0, 1, 0, 0]],
            'false reachable': [[2, 3, 4, 1, 3, 4]],
            'disconnected flat cluster': [[2, 3, 4, 1, 7, 7]],
        })

    def test_gap_between_neighbors_with_parents(self):
        # Every cell has a v-1 neighbor, but a shortcut was ignored.
        grid = [[2, 0, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0]]
        good = [[2, 3, 4, 5], [1, 1, 1, 5], [8, 7, 6, 6]]
        self.assertTrue(validate_value_map(grid, good))
        grid[1][0] = 0  # opens a shortcut from the goal to the bottom row
        stale = [[2, 3, 4, 5], [3, 1, 1, 5], [8, 7, 6, 6]]
        self.assertFalse(validate_value_map(grid, stale))

    def test_corrupted_small_reference(self):
        grid = read_map('example_map.txt')
        values = read_map('expected_small_value_map.txt')
        for delta in (-1, 1):
            broken = copy.deepcopy(values)
            broken[12][1] += delta * 2
            with self.subTest(delta=delta):
                self.assertFalse(validate_value_map(grid, broken))


if __name__ == '__main__':
    unittest.main()
