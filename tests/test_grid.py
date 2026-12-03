
"""Member 1 — focused tests for the implicit grid graph."""

import unittest

import numpy as np

from grid import (
    DIRECTIONS,
    copy_map,
    find_goal,
    get_neighbors,
    validate_map,
    validate_start,
)


class GridTests(unittest.TestCase):

    def test_rectangular_open_boundary_and_singleton(self):
        for grid in (
            [[0, 1, 2], [0, 0, 0]],
            [[2]],
            ((2, 0), (1, 0)),
        ):
            with self.subTest(grid=grid):
                self.assertIsNone(validate_map(grid))

    def test_goal_location_row_column(self):
        grid = [[0, 0, 1], [0, 0, 2]]
        self.assertEqual(find_goal(grid), (1, 2))

    def test_invalid_map_shapes(self):
        invalid_maps = (
            None,
            [],
            [[]],
            [[2], [0, 1]],
            [2, 0],
            [[2], 0],
            ["20"],
            {0: [2]},
            np.array(2),
            np.zeros((1, 1, 1)),
            np.empty((2, 0), dtype=int),
        )

        for grid in invalid_maps:
            with self.subTest(grid=grid):
                with self.assertRaises(ValueError):
                    validate_map(grid)

    def test_invalid_cell_codes_and_types(self):
        invalid_cells = (
            -1, 3, 0.5, 0.0, True,
            np.bool_(False), "0", None,
            complex(0), np.timedelta64(0, "D"),
        )

        for cell in invalid_cells:
            with self.subTest(cell=cell):
                with self.assertRaises(ValueError):
                    validate_map([[2, cell]])

    def test_unique_goal_required(self):
        for grid in ([[0, 1]], [[2, 2]], [[2], [2]]):
            for function in (validate_map, find_goal):
                with self.subTest(
                    grid=grid,
                    function=function.__name__,
                ):
                    with self.assertRaises(ValueError):
                        function(grid)

    def test_numpy_integer_inputs(self):
        grid = np.array(
            [[0, 1, 2], [0, 0, 0]],
            dtype=np.uint8,
        )

        self.assertIsNone(validate_map(grid))
        self.assertEqual(find_goal(grid), (0, 2))

        self.assertIsNone(
            validate_start(grid, (np.int64(1), np.uint8(2)))
        )

        self.assertIsNone(
            validate_map([[np.int32(2), np.int64(0)]])
        )

    def test_start_free_or_goal(self):
        grid = [[0, 1, 2], [0, 0, 0]]

        for start in ((0, 0), (0, 2), (1, 2)):
            with self.subTest(start=start):
                self.assertIsNone(validate_start(grid, start))

    def test_start_invalid_bounds_obstacle_and_type(self):
        grid = [[0, 1, 2], [0, 0, 0]]

        invalid_starts = (
            (-1, 0), (0, -1), (2, 0), (0, 3),
            (0, 1), (0.5, 0), (0.0, 0),
            (True, 0), (0, np.bool_(False)),
            (0, "2"), None, (0,), (0, 1, 2), "00",
        )

        for start in invalid_starts:
            with self.subTest(start=start):
                with self.assertRaises(ValueError):
                    validate_start(grid, start)

    def test_center_priority(self):
        expected = [
            (0, 1), (1, 2), (2, 1), (1, 0),
            (0, 2), (2, 2), (2, 0), (0, 0),
        ]

        self.assertEqual(
            get_neighbors(1, 1, 3, 5),
            expected,
        )

        self.assertEqual(
            DIRECTIONS,
            (
                (-1, 0), (0, 1), (1, 0), (0, -1),
                (-1, 1), (1, 1), (1, -1), (-1, -1),
            ),
        )

    def test_edge_and_corner_priority(self):
        self.assertEqual(
            get_neighbors(0, 0, 3, 5),
            [(0, 1), (1, 0), (1, 1)],
        )

        self.assertEqual(
            get_neighbors(0, 2, 3, 5),
            [(0, 3), (1, 2), (0, 1), (1, 3), (1, 1)],
        )

        self.assertEqual(
            get_neighbors(2, 4, 3, 5),
            [(1, 4), (2, 3), (1, 3)],
        )

    def test_single_row_column_and_cell(self):
        self.assertEqual(
            get_neighbors(0, 1, 1, 3),
            [(0, 2), (0, 0)],
        )

        self.assertEqual(
            get_neighbors(1, 0, 3, 1),
            [(0, 0), (2, 0)],
        )

        self.assertEqual(
            get_neighbors(0, 0, 1, 1),
            [],
        )

    def test_unsigned_neighbor_arithmetic(self):
        self.assertEqual(
            get_neighbors(np.uint8(0), np.uint8(0), 2, 2),
            [(0, 1), (1, 0), (1, 1)],
        )

    def test_neighbors_are_geometric_not_obstacle_filtered(self):
        grid = [[2, 1], [1, 0]]

        self.assertEqual(
            get_neighbors(0, 0, len(grid), len(grid[0])),
            [(0, 1), (1, 0), (1, 1)],
        )

    def test_copy_isolation(self):
        grid = [[2, 0], [1, 0]]
        copied = copy_map(grid)

        self.assertEqual(copied, grid)
        self.assertIsNot(copied, grid)

        for original_row, copied_row in zip(grid, copied):
            self.assertIsNot(original_row, copied_row)

        copied[0][1] = 300
        self.assertEqual(grid[0][1], 0)

        grid[1][1] = 1
        self.assertEqual(copied[1][1], 0)

    def test_copy_normalizes_uint8_and_prevents_label_overflow(self):
        grid = np.array([[2, 0]], dtype=np.uint8)
        copied = copy_map(grid)

        self.assertIs(type(copied[0][0]), int)
        self.assertIs(type(copied[0][1]), int)

        copied[0][1] = 256

        self.assertEqual(copied[0][1], 256)
        self.assertEqual(grid[0, 1], 0)
