"""Tests for BFS value-map propagation, using local grid-utility fixtures."""

from pathlib import Path
import unittest
from unittest.mock import patch

from grid import DIRECTIONS
from wavefront import generate_value_map


def _copy_grid(grid):
    """Local stand-in for M1's copy_map until that dependency is integrated."""
    return [list(row) for row in grid]


def _ordered_neighbors(row, col, rows, cols):
    """Local stand-in for M1's bounds-checked, ordered neighbor helper."""
    neighbors = []
    for row_offset, col_offset in DIRECTIONS:
        neighbor_row = row + row_offset
        neighbor_col = col + col_offset
        if 0 <= neighbor_row < rows and 0 <= neighbor_col < cols:
            neighbors.append((neighbor_row, neighbor_col))
    return neighbors


class WavefrontTests(unittest.TestCase):
    def generate(self, grid, goal):
        with patch("wavefront.copy_map", side_effect=_copy_grid), patch(
            "wavefront.get_neighbors", side_effect=_ordered_neighbors
        ):
            return generate_value_map(grid, goal)

    def test_single_goal_returns_independent_complete_map(self):
        grid = [[2]]
        result = self.generate(grid, (0, 0))

        self.assertEqual(result, [[2]])
        self.assertIsNot(result, grid)
        self.assertIsNot(result[0], grid[0])

    def test_diagonal_corner_crossing_is_allowed(self):
        grid = [[2, 1], [1, 0]]
        self.assertEqual(self.generate(grid, (0, 0)), [[2, 1], [1, 3]])

    def test_rectangular_open_grid_has_complete_chebyshev_labels(self):
        grid = [[0] * 5 for _ in range(3)]
        grid[1][2] = 2
        expected = [
            [4, 3, 3, 3, 4],
            [4, 3, 2, 3, 4],
            [4, 3, 3, 3, 4],
        ]
        self.assertEqual(self.generate(grid, (1, 2)), expected)

    def test_obstacles_and_isolated_free_regions_are_preserved(self):
        grid = [
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 1, 2, 1, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
        ]
        expected = [
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 1, 2, 1, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
        ]
        self.assertEqual(self.generate(grid, (2, 2)), expected)

    def test_small_reference_fixture_and_input_immutability(self):
        root = Path(__file__).resolve().parents[1]

        def read_grid(filename):
            path = root / "data" / filename
            return [
                [int(cell) for cell in line.split()]
                for line in path.read_text(encoding="utf-8").splitlines()
            ]

        grid = read_grid("example_map.txt")
        original = [row[:] for row in grid]
        expected = read_grid("expected_small_value_map.txt")

        self.assertEqual(self.generate(grid, (2, 17)), expected)
        self.assertEqual(grid, original)

    def test_long_corridor_labels_exceed_byte_range(self):
        grid = [[0] * 300]
        grid[0][299] = 2
        original = [row[:] for row in grid]

        result = self.generate(grid, (0, 299))

        self.assertEqual(result[0][0], 301)
        self.assertEqual(result[0][298], 3)
        self.assertEqual(result[0][299], 2)
        self.assertEqual(grid, original)
