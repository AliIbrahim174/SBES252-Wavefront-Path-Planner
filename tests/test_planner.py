"""Member 3 — end-to-end tests of the public planner interface.

The real planner is used, and every output is checked again with the
independent validators. Public coordinates are 1-based.
"""
import contextlib
import copy
import io
from pathlib import Path
import unittest

import numpy as np

from data_loader import load_example_map, load_maze
from grid import find_goal
from path_validation import calculate_path_length, validate_trajectory
from planner import planner
from value_map_validation import validate_value_map

DATA = Path(__file__).resolve().parents[1] / 'data'


def read_map(name):
    return [[int(cell) for cell in line.split()] for line in (DATA / name).read_text().splitlines()]


class PlannerCase(unittest.TestCase):
    def run_and_validate(self, grid, row, col):
        """Run the planner, check both outputs and that the input is unchanged."""
        original = copy.deepcopy(grid)
        value_map, public_path = planner(grid, row, col)
        np.testing.assert_array_equal(grid, original)
        self.assertTrue(validate_value_map(grid, value_map))

        # Output containers: nested lists of Python integers.
        self.assertIs(type(value_map), list)
        self.assertIs(type(public_path), list)
        for line in value_map + public_path:
            self.assertIs(type(line), list)
            self.assertTrue(all(type(number) is int for number in line))
        self.assertTrue(all(len(cell) == 2 for cell in public_path))

        # The validators work with internal 0-based coordinates.
        path = [(r - 1, c - 1) for r, c in public_path]
        start = (int(row) - 1, int(col) - 1)
        self.assertTrue(validate_trajectory(grid, value_map, path, start, find_goal(grid)))
        return value_map, public_path


class OfficialEnvironmentTests(PlannerCase):
    def check_official(self, value_map, path, start, goal, start_value, maximum, moves):
        self.assertEqual(value_map[start[0] - 1][start[1] - 1], start_value)
        self.assertEqual(max(max(row) for row in value_map), maximum)
        self.assertEqual((path[0], path[-1]), (start, goal))
        self.assertEqual(len(path), moves + 1)
        self.assertEqual(calculate_path_length(path), moves)
        # Neither official map has an unreachable free cell.
        self.assertEqual(sum(row.count(0) for row in value_map), 0)

    def test_small_environment(self):
        value_map, path = self.run_and_validate(load_example_map(), 13, 2)
        self.assertEqual(value_map, read_map('expected_small_value_map.txt'))
        self.assertEqual((len(value_map), len(value_map[0])), (14, 20))
        self.check_official(value_map, path, [13, 2], [3, 18], 21, 21, 19)

    def test_large_maze(self):
        value_map, path = self.run_and_validate(load_maze(DATA / 'maze.mat'), 45, 4)
        self.assertEqual((len(value_map), len(value_map[0])), (242, 242))
        self.check_official(value_map, path, [45, 4], [5, 150], 2235, 2286, 2233)

    def test_large_maze_as_raw_uint8_array(self):
        from scipy.io import loadmat
        maze = loadmat(DATA / 'maze.mat')['map']
        self.assertEqual(maze.dtype, np.uint8)
        value_map, path = self.run_and_validate(maze, np.uint8(45), np.uint8(4))
        self.assertEqual(maze.dtype, np.uint8)
        self.check_official(value_map, path, [45, 4], [5, 150], 2235, 2286, 2233)


class CoordinateConversionTests(PlannerCase):
    def test_non_square_rows_and_columns_are_not_swapped(self):
        grid = [[0, 0, 0, 0, 2], [1, 1, 1, 1, 1]]
        value_map, path = self.run_and_validate(grid, 1, 1)
        self.assertEqual(value_map, [[6, 5, 4, 3, 2], [1, 1, 1, 1, 1]])
        self.assertEqual(path, [[1, 1], [1, 2], [1, 3], [1, 4], [1, 5]])

    def test_last_row_and_column(self):
        _, path = self.run_and_validate([[2, 0, 0], [0, 0, 0]], 2, 3)
        self.assertEqual((path[0], path[-1]), ([2, 3], [1, 1]))

    def test_keyword_arguments(self):
        value_map, path = planner(map=[[2, 0]], start_row=1, start_column=2)
        self.assertEqual((value_map, path), ([[2, 3]], [[1, 2], [1, 1]]))

    def test_open_grid_distances_for_every_start_and_goal(self):
        # In an open grid the distance is the Chebyshev distance.
        rows, cols = 3, 4
        cells = [(r, c) for r in range(rows) for c in range(cols)]
        for goal_row, goal_col in cells:
            grid = [[0] * cols for _ in range(rows)]
            grid[goal_row][goal_col] = 2
            expected = [[max(abs(r - goal_row), abs(c - goal_col)) + 2 for c in range(cols)]
                        for r in range(rows)]
            for row, col in cells:
                with self.subTest(goal=(goal_row, goal_col), start=(row, col)):
                    value_map, path = self.run_and_validate(grid, row + 1, col + 1)
                    self.assertEqual(value_map, expected)
                    self.assertEqual(len(path), expected[row][col] - 1)


class SpecialCaseTests(PlannerCase):
    def test_unreachable_start_returns_complete_value_map(self):
        value_map, path = self.run_and_validate([[2, 1, 0], [1, 1, 1], [0, 1, 0]], 3, 3)
        self.assertEqual(path, [])
        self.assertIsNone(calculate_path_length(path))
        self.assertEqual(value_map, [[2, 1, 0], [1, 1, 1], [0, 1, 0]])

    def test_unreachable_start_still_propagates_from_goal(self):
        value_map, path = self.run_and_validate([[2, 0, 1, 0], [0, 0, 1, 0]], 1, 4)
        self.assertEqual(path, [])
        self.assertEqual(value_map, [[2, 3, 1, 0], [3, 3, 1, 0]])

    def test_start_is_goal(self):
        self.assertEqual(planner([[2]], 1, 1), ([[2]], [[1, 1]]))
        value_map, path = self.run_and_validate([[0, 2, 0]], 1, 2)
        self.assertEqual((value_map, path), ([[3, 2, 3]], [[1, 2]]))

    def test_corner_crossing(self):
        value_map, path = self.run_and_validate([[2, 1], [1, 0]], 2, 2)
        self.assertEqual((value_map[1][1], path), (3, [[2, 2], [1, 1]]))

    def test_long_corridor_above_255(self):
        value_map, path = self.run_and_validate([[2] + [0] * 399], 1, 400)
        self.assertEqual((value_map[0][399], len(path)), (401, 400))


class MovementPriorityTests(PlannerCase):
    def test_preferred_first_move(self):
        # name: (internal goal, internal start, expected public second cell)
        cases = {
            'up before upper right': ((0, 2), (2, 1), [2, 2]),
            'right before upper right': ((0, 2), (1, 0), [2, 2]),
            'down before lower right': ((2, 2), (0, 1), [2, 2]),
            'left before lower left': ((2, 0), (1, 2), [2, 2]),
        }
        for name, (goal, start, second) in cases.items():
            grid = [[0] * 3 for _ in range(3)]
            grid[goal[0]][goal[1]] = 2
            with self.subTest(name):
                _, path = self.run_and_validate(grid, start[0] + 1, start[1] + 1)
                self.assertEqual(len(path), 3)
                self.assertEqual(path[1], second)


class NumpyAndImmutabilityTests(PlannerCase):
    def test_numpy_grid_dtypes_and_coordinate_types(self):
        for dtype in (np.uint8, np.int8, np.int32, np.int64, np.uint64):
            for number in (np.uint8, np.int64, np.uint64):
                with self.subTest(grid=dtype.__name__, coordinate=number.__name__):
                    grid = np.array([[2, 0, 0]], dtype=dtype)
                    value_map, path = self.run_and_validate(grid, number(1), number(3))
                    self.assertEqual(grid.dtype, dtype)
                    self.assertEqual((value_map, path), ([[2, 3, 4]], [[1, 3], [1, 2], [1, 1]]))

    def test_nested_list_of_numpy_integers(self):
        grid = [[np.uint8(2), np.uint8(0)]]
        value_map, path = self.run_and_validate(grid, 1, 2)
        self.assertEqual((value_map, path), ([[2, 3]], [[1, 2], [1, 1]]))
        self.assertIs(type(grid[0][0]), np.uint8)

    def test_deterministic_independent_and_silent(self):
        grid = [[2, 0], [0, 0]]
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            first = planner(grid, 2, 2)
            second = planner(grid, 2, 2)
        self.assertEqual(first, second)
        self.assertEqual(output.getvalue(), '')
        # Changing a result must not affect the input or another result.
        first[0][0][1] = 99
        first[1][0][0] = 99
        self.assertEqual(grid, [[2, 0], [0, 0]])
        self.assertEqual(second, ([[2, 3], [3, 3]], [[2, 2], [1, 1]]))


class InvalidInputTests(unittest.TestCase):
    def assert_rejected(self, grid, row, col):
        original = copy.deepcopy(grid)
        with self.assertRaises(ValueError):
            planner(grid, row, col)
        self.assertEqual(repr(grid), repr(original))

    def test_invalid_maps(self):
        cases = {
            'no goal': [[0, 0]], 'two goals': [[2, 2]],
            'bad code': [[2, 3]], 'negative code': [[2, -1]],
            'fractional code': [[2, 0.5]], 'float goal': [[2.0, 0]],
            'bool code': [[2, False]], 'string code': [[2, '0']],
            'ragged': [[2, 0], [0]], 'empty': [], 'empty row': [[]],
            'one dimension': [2, 0], 'not a map': None,
            'float array': np.array([[2.0, 0.0]]),
            'three dimensions': np.zeros((2, 2, 2), dtype=int),
        }
        for name, grid in cases.items():
            with self.subTest(name):
                self.assert_rejected(grid, 1, 1)

    def test_invalid_start(self):
        grid = [[2, 1], [0, 0]]
        cases = {
            'obstacle': (1, 2), 'row zero': (0, 1), 'column zero': (1, 0),
            'row too large': (3, 1), 'column too large': (1, 3), 'negative': (-1, 1),
            'fraction': (1.5, 1), 'whole float': (1, 1.0), 'numpy float': (np.float64(1), 1),
            'bool': (True, 1), 'numpy bool': (1, np.bool_(True)),
            'numpy duration': (np.timedelta64(1, 'D'), 1),
            'string': ('1', 1), 'none': (None, 1),
        }
        for name, (row, col) in cases.items():
            with self.subTest(name):
                self.assert_rejected(grid, row, col)


if __name__ == '__main__':
    unittest.main()
