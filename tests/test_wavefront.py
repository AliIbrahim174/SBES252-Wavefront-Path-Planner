
"""Member 2 — BFS tests using the integrated grid utilities."""

from pathlib import Path
import unittest

import numpy as np

from data_loader import load_example_map, load_maze
from grid import find_goal
from wavefront import generate_value_map


ROOT = Path(__file__).resolve().parents[1]


class WavefrontTests(unittest.TestCase):

    def test_single_goal_returns_independent_complete_map(self):
        grid = [[2]]

        result = generate_value_map(grid, (0, 0))

        self.assertEqual(result, [[2]])
        self.assertIsNot(result, grid)
        self.assertIsNot(result[0], grid[0])

    def test_diagonal_corner_crossing_is_allowed(self):
        grid = [[2, 1], [1, 0]]

        self.assertEqual(
            generate_value_map(grid, (0, 0)),
            [[2, 1], [1, 3]],
        )

    def test_rectangular_open_grid_has_complete_chebyshev_labels(self):
        grid = [[0] * 5 for _ in range(3)]
        grid[1][2] = 2

        expected = [
            [4, 3, 3, 3, 4],
            [4, 3, 2, 3, 4],
            [4, 3, 3, 3, 4],
        ]

        self.assertEqual(
            generate_value_map(grid, (1, 2)),
            expected,
        )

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

        self.assertEqual(
            generate_value_map(grid, (2, 2)),
            expected,
        )

    def test_small_reference_fixture_and_input_immutability(self):
        grid = load_example_map()
        original = [row[:] for row in grid]

        expected_path = (
            ROOT / "data" / "expected_small_value_map.txt"
        )

        expected = [
            [int(cell) for cell in line.split()]
            for line in expected_path.read_text(
                encoding="utf-8"
            ).splitlines()
        ]

        goal = find_goal(grid)
        result = generate_value_map(grid, goal)

        self.assertEqual(result, expected)
        self.assertEqual(grid, original)

    def test_long_corridor_labels_exceed_byte_range(self):
        grid = [[0] * 300]
        grid[0][299] = 2
        original = [row[:] for row in grid]

        result = generate_value_map(grid, (0, 299))

        self.assertEqual(result[0][0], 301)
        self.assertEqual(result[0][298], 3)
        self.assertEqual(result[0][299], 2)
        self.assertEqual(grid, original)

    def test_numpy_uint8_corridor_prevents_overflow(self):
        grid = np.zeros((1, 300), dtype=np.uint8)
        grid[0, 299] = 2

        original = grid.copy()

        result = generate_value_map(grid, (0, 299))

        self.assertEqual(
            result,
            [list(range(301, 1, -1))],
        )

        for cell in result[0]:
            self.assertIs(type(cell), int)

        self.assertTrue(np.array_equal(grid, original))

    def test_original_large_maze(self):
        grid = load_maze(ROOT / "data" / "maze.mat")
        original = [row[:] for row in grid]

        goal = find_goal(grid)
        result = generate_value_map(grid, goal)

        # Verify dimensions and reference coordinates.
        self.assertEqual(len(result), 242)
        self.assertTrue(
            all(len(row) == 242 for row in result)
        )

        self.assertEqual(goal, (4, 149))
        self.assertEqual(result[4][149], 2)
        self.assertEqual(result[44][3], 2235)

        maximum_label = 0
        unreachable_cells = 0

        # Verify cell preservation and output types.
        for row in range(len(grid)):
            for col in range(len(grid[row])):
                original_value = grid[row][col]
                value = result[row][col]

                self.assertIs(type(value), int)

                if original_value == 1:
                    self.assertEqual(value, 1)

                elif original_value == 2:
                    self.assertEqual(value, 2)

                else:
                    self.assertTrue(value == 0 or value >= 3)

                    if value == 0:
                        unreachable_cells += 1

                if value > maximum_label:
                    maximum_label = value

        self.assertEqual(maximum_label, 2286)
        self.assertEqual(unreachable_cells, 0)

        # The original environment must remain unchanged.
        self.assertEqual(grid, original)
        self.assertIsNot(result, grid)

        for original_row, result_row in zip(grid, result):
            self.assertIsNot(original_row, result_row)
