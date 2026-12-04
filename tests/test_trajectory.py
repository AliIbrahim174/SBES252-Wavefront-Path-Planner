"""Member 3 — tests for trajectory extraction and path validation.

All value maps are hand-written fixtures, so the BFS is not needed.
"""
import copy
from pathlib import Path
import unittest

import numpy as np

from data_loader import load_example_map, load_maze
from grid import find_goal
from value_map_validation import validate_value_map
from wavefront import generate_value_map


from path_validation import calculate_path_length, validate_trajectory
from trajectory import extract_trajectory, select_next_cell

DATA = Path(__file__).resolve().parents[1] / 'data'


def read_map(name):
    return [[int(cell) for cell in line.split()] for line in (DATA / name).read_text().splitlines()]


# Open 3x3, goal at (0, 2).
OPEN_GRID = [[0, 0, 2], [0, 0, 0], [0, 0, 0]]
OPEN_VALUES = [[4, 3, 2], [4, 3, 3], [4, 4, 4]]
# Cells that are cut off from the goal.
CUT_GRID = [[2, 1, 0], [1, 1, 1], [0, 1, 0]]
CUT_VALUES = [[2, 1, 0], [1, 1, 1], [0, 1, 0]]


class SelectNextCellTests(unittest.TestCase):
    def test_up_beats_upper_right(self):
        self.assertEqual(select_next_cell(OPEN_VALUES, (2, 1)), (1, 1))

    def test_each_direction_priority(self):
        # Neighbors of the center (1, 1) in the official order.
        order = [(0, 1), (1, 2), (2, 1), (1, 0), (0, 2), (2, 2), (2, 0), (0, 0)]
        for index, expected in enumerate(order):
            values = [[1, 1, 1], [1, 4, 1], [1, 1, 1]]
            for row, col in order[index:]:
                values[row][col] = 3
            with self.subTest(expected=expected):
                self.assertEqual(select_next_cell(values, (1, 1)), expected)

    def test_none_for_goal_unreached_and_obstacle(self):
        self.assertIsNone(select_next_cell(OPEN_VALUES, (0, 2)))
        self.assertIsNone(select_next_cell(CUT_VALUES, (2, 0)))
        self.assertIsNone(select_next_cell(CUT_VALUES, (0, 1)))

    def test_none_without_descending_neighbor(self):
        self.assertIsNone(select_next_cell([[2, 1, 7]], (0, 2)))


class ExtractTrajectoryTests(unittest.TestCase):
    def test_tie_break_path(self):
        self.assertEqual(extract_trajectory(OPEN_VALUES, (2, 1), (0, 2)), [(2, 1), (1, 1), (0, 2)])

    def test_unreachable(self):
        self.assertEqual(extract_trajectory(CUT_VALUES, (2, 2), (0, 0)), [])

    def test_start_is_goal(self):
        self.assertEqual(extract_trajectory([[2]], (0, 0), (0, 0)), [(0, 0)])

    def test_corner_crossing(self):
        self.assertEqual(extract_trajectory([[2, 1], [1, 3]], (1, 1), (0, 0)), [(1, 1), (0, 0)])

    def test_long_corridor_above_255(self):
        values = [list(range(2, 402))]
        path = extract_trajectory(values, (0, 399), (0, 0))
        self.assertEqual(path, [(0, col) for col in range(399, -1, -1)])

    def test_small_reference_map(self):
        grid = read_map('example_map.txt')
        values = read_map('expected_small_value_map.txt')
        path = extract_trajectory(values, (12, 1), (2, 17))
        self.assertEqual((len(path), path[0], path[-1]), (20, (12, 1), (2, 17)))
        self.assertTrue(validate_trajectory(grid, values, path, (12, 1), (2, 17)))

    def test_input_unchanged_deterministic_python_ints(self):
        values = copy.deepcopy(OPEN_VALUES)
        start = (np.int64(2), np.int64(0))
        first = extract_trajectory(values, start, (0, 2))
        self.assertEqual(first, extract_trajectory(values, start, (0, 2)))
        self.assertEqual(values, OPEN_VALUES)
        self.assertTrue(all(type(number) is int for cell in first for number in cell))

    def test_corrupted_maps_raise(self):
        cases = {
            'broken chain': ([[2, 1, 4]], (0, 2), (0, 0)),
            'non-goal 2 on the way': ([[2, 2, 3]], (0, 2), (0, 0)),
            'non-goal 2 at start': ([[2, 2]], (0, 1), (0, 0)),
            'obstacle start': ([[2, 1]], (0, 1), (0, 0)),
            'wrong goal label': ([[3, 4]], (0, 1), (0, 0)),
        }
        for name, (values, start, goal) in cases.items():
            with self.subTest(name), self.assertRaises(ValueError):
                extract_trajectory(values, start, goal)


class ValidateTrajectoryTests(unittest.TestCase):
    def check(self, path, start=(2, 1), goal=(0, 2)):
        return validate_trajectory(OPEN_GRID, OPEN_VALUES, path, start, goal)

    def test_accepts_every_optimal_route(self):
        self.assertTrue(self.check([(2, 1), (1, 1), (0, 2)]))
        self.assertTrue(self.check([(2, 1), (1, 2), (0, 2)]))
        self.assertTrue(self.check([[2, 1], [1, 2], [0, 2]]))

    def test_rejects_bad_paths(self):
        cases = {
            'wrong start': [(2, 0), (1, 1), (0, 2)],
            'wrong end': [(2, 1), (1, 1), (0, 1)],
            'nonadjacent': [(2, 1), (0, 0), (0, 2)],
            'repeated cell': [(2, 1), (2, 1), (0, 2)],
            'no descent': [(2, 1), (2, 2), (0, 2)],
            'too short': [(2, 1), (0, 2)],
            'too long': [(2, 1), (1, 0), (0, 1), (0, 2)],
            'out of bounds': [(2, 1), (1, 3), (0, 2)],
            'negative index': [(2, 1), (-2, 1), (0, 2)],
            'bad pair': [(2, 1), (1,), (0, 2)],
            'float': [(2, 1), (1.0, 1), (0, 2)],
            'bool': [(2, 1), (True, 1), (0, 2)],
            'not a cell': [(2, 1), None, (0, 2)],
        }
        for name, path in cases.items():
            with self.subTest(name):
                self.assertFalse(self.check(path))
        self.assertFalse(self.check(None))

    def test_rejects_obstacle_entry(self):
        # The value map deliberately disagrees with the grid at (0, 1).
        self.assertFalse(validate_trajectory([[2, 1, 0]], [[2, 3, 4]],
                                             [(0, 2), (0, 1), (0, 0)], (0, 2), (0, 0)))

    def test_empty_path(self):
        self.assertTrue(validate_trajectory(CUT_GRID, CUT_VALUES, [], (2, 2), (0, 0)))
        self.assertFalse(self.check([]))
        self.assertFalse(validate_trajectory(CUT_GRID, CUT_VALUES, [(2, 2)], (2, 2), (0, 0)))

    def test_start_is_goal(self):
        self.assertTrue(validate_trajectory([[2]], [[2]], [(0, 0)], (0, 0), (0, 0)))
    def test_rejects_numpy_duration_coordinates(self):
        for unit in ("D", "ns"):
            path = [
                (2, 1),
                (np.timedelta64(1, unit), 1),
                (0, 2),
            ]

            with self.subTest(unit=unit):
                self.assertFalse(self.check(path))


class PathLengthTests(unittest.TestCase):
    def test_lengths(self):
        self.assertIsNone(calculate_path_length([]))
        self.assertEqual(calculate_path_length([(0, 0)]), 0)
        self.assertEqual(calculate_path_length([(2, 1), (1, 1), (0, 2)]), 2)



class OfficialEnvironmentIntegrationTests(unittest.TestCase):
    """Verify M1, M2 and M3 integration without the public planner."""

    def check_environment(
        self,
        grid,
        start,
        expected_goal,
        expected_moves,
        expected_maximum,
    ):
        # Preserve the original environment.
        original_grid = copy.deepcopy(grid)

        # Member 1: find the goal.
        goal = find_goal(grid)
        self.assertEqual(goal, expected_goal)

        # Member 2: generate the complete value map.
        value_map = generate_value_map(grid, goal)

        # Member 3: independently validate the value map.
        self.assertTrue(
            validate_value_map(grid, value_map)
        )

        # Check known reference values.
        self.assertEqual(
            value_map[start[0]][start[1]],
            expected_moves + 2,
        )

        self.assertEqual(
            max(max(row) for row in value_map),
            expected_maximum,
        )

        original_values = copy.deepcopy(value_map)

        # Member 3: extract the optimal trajectory.
        trajectory = extract_trajectory(
            value_map, start, goal
        )

        # Verify both endpoints.
        self.assertTrue(trajectory)
        self.assertEqual(trajectory[0], start)
        self.assertEqual(trajectory[-1], goal)

        # Verify optimal path length.
        self.assertEqual(
            calculate_path_length(trajectory),
            expected_moves,
        )

        self.assertEqual(
            len(trajectory),
            expected_moves + 1,
        )

        # Independently verify the extracted trajectory.
        self.assertTrue(
            validate_trajectory(
                grid,
                value_map,
                trajectory,
                start,
                goal,
            )
        )

        # The internal coordinates must be Python integers.
        for cell in trajectory:
            self.assertIsInstance(cell, tuple)
            self.assertEqual(len(cell), 2)

            for coordinate in cell:
                self.assertIs(type(coordinate), int)

        # Repeated extraction must produce the same path.
        self.assertEqual(
            extract_trajectory(value_map, start, goal),
            trajectory,
        )

        # Verify that neither input was modified.
        self.assertEqual(grid, original_grid)
        self.assertEqual(value_map, original_values)

        return value_map

    def test_small_official_environment(self):
        grid = load_example_map()

        value_map = self.check_environment(
            grid=grid,
            start=(12, 1),
            expected_goal=(2, 17),
            expected_moves=19,
            expected_maximum=21,
        )

        # Compare the complete result against the fixture.
        expected = read_map(
            "expected_small_value_map.txt"
        )

        self.assertEqual(value_map, expected)

    def test_large_official_environment(self):
        grid = load_maze(DATA / "maze.mat")

        self.check_environment(
            grid=grid,
            start=(44, 3),
            expected_goal=(4, 149),
            expected_moves=2233,
            expected_maximum=2286,
        )


if __name__ == '__main__':
    unittest.main()
