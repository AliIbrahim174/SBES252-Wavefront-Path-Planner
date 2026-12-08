"""Member 4 — Focused tests for planner benchmarking and test environments."""

import random
import unittest
from unittest.mock import patch

from benchmark import benchmark_planner
from test_environments import generate_test_environment


class TestBenchmarkPlanner(unittest.TestCase):

    def setUp(self):
        self.grid = [
            [1, 1, 1, 1, 1],
            [1, 0, 0, 2, 1],
            [1, 0, 0, 0, 1],
            [1, 0, 0, 0, 1],
            [1, 1, 1, 1, 1],
        ]

    def test_actual_planner_produces_valid_benchmark_result(self):
        result = benchmark_planner(self.grid, 4, 2)

        self.assertEqual(result["rows"], 5)
        self.assertEqual(result["cols"], 5)
        self.assertEqual(result["cells"], 25)
        self.assertGreaterEqual(result["reachable_cells"], 1)
        self.assertIsInstance(result["path_moves"], int)
        self.assertGreaterEqual(result["path_moves"], 0)
        self.assertEqual(len(result["runs_seconds"]), 3)
        self.assertEqual(
            result["runtime_seconds"],
            sorted(result["runs_seconds"])[1],
        )
        self.assertIsNone(result["peak_memory_bytes"])

    def test_planner_called_once_for_warmup_and_three_measurements(self):
        from benchmark import planner as real_planner

        with patch("benchmark.planner", wraps=real_planner) as mocked:
            benchmark_planner(self.grid, 4, 2)

        self.assertEqual(mocked.call_count, 4)

        for call in mocked.call_args_list:
            self.assertEqual(call.args[1:], (4, 2))

    def test_unreachable_start_returns_no_path(self):
        grid = [
            [1, 1, 1, 1, 1],
            [1, 2, 1, 0, 1],
            [1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1],
            [1, 1, 1, 1, 1],
        ]

        result = benchmark_planner(grid, 4, 2)

        self.assertEqual(result["reachable_cells"], 1)
        self.assertIsNone(result["path_moves"])

    def test_start_at_goal_has_zero_path_moves(self):
        grid = [
            [1, 1, 1],
            [1, 2, 1],
            [1, 1, 1],
        ]

        result = benchmark_planner(grid, 2, 2)

        self.assertEqual(result["reachable_cells"], 1)
        self.assertEqual(result["path_moves"], 0)

    def test_input_grid_is_not_modified(self):
        original = [row[:] for row in self.grid]

        benchmark_planner(self.grid, 4, 2)

        self.assertEqual(self.grid, original)

    
    def test_timing_uses_median_of_three_measured_runs(self):
        # Simulate controlled clock readings.
        # Warm-up is excluded from the measured durations.
        clock_values = [
            10.0, 10.3,
            20.0, 20.1,
            30.0, 30.2,
        ]

        with patch(
            "benchmark.time.perf_counter",
            side_effect=clock_values,
        ):
            result = benchmark_planner(self.grid, 4, 2)

        expected_runs = [0.3, 0.1, 0.2]

        # Verify that exactly three measured runs are returned.
        self.assertEqual(
            len(result["runs_seconds"]),
            len(expected_runs),
        )

        # Compare floating-point values with numerical tolerance.
        for actual, expected in zip(
            result["runs_seconds"],
            expected_runs,
        ):
            self.assertAlmostEqual(
                actual,
                expected,
                places=7,
            )

        # The median of the three measurements must be 0.2.
        self.assertAlmostEqual(
            result["runtime_seconds"],
            0.2,
            places=7,
        )


    def test_result_has_exact_required_keys(self):
        result = benchmark_planner(self.grid, 4, 2)

        self.assertEqual(
            set(result),
            {
                "rows",
                "cols",
                "cells",
                "reachable_cells",
                "path_moves",
                "runtime_seconds",
                "runs_seconds",
                "peak_memory_bytes",
            },
        )

    def test_all_measured_runtimes_are_nonnegative(self):
        result = benchmark_planner(self.grid, 4, 2)

        self.assertEqual(len(result["runs_seconds"]), 3)

        for runtime in result["runs_seconds"]:
            self.assertGreaterEqual(runtime, 0.0)


    def test_narrow_corridor_fixture(self):
        grid = [
            [1, 1, 1, 1, 1, 1, 1],
            [1, 2, 0, 0, 0, 0, 1],
            [1, 1, 1, 1, 1, 1, 1],
        ]

        result = benchmark_planner(grid, 2, 6)

        self.assertEqual(result["reachable_cells"], 5)
        self.assertEqual(result["path_moves"], 4)

    def test_corner_crossing_fixture(self):
        grid = [
            [2, 1],
            [1, 0],
        ]

        result = benchmark_planner(grid, 2, 2)

        self.assertEqual(result["reachable_cells"], 2)
        self.assertEqual(result["path_moves"], 1)



class TestGenerateTestEnvironment(unittest.TestCase):

    def test_same_seed_produces_same_environment(self):
        first = generate_test_environment(8, 9, 0.3, 42)
        second = generate_test_environment(8, 9, 0.3, 42)

        self.assertEqual(first, second)

    def test_boundary_is_always_blocked(self):
        grid, start, goal = generate_test_environment(8, 9, 0.3, 42)

        self.assertTrue(all(value == 1 for value in grid[0]))
        self.assertTrue(all(value == 1 for value in grid[-1]))

        for row in grid:
            self.assertEqual(row[0], 1)
            self.assertEqual(row[-1], 1)

    def test_start_and_goal_are_distinct_interior_free_cells(self):
        grid, start, goal = generate_test_environment(8, 9, 0.5, 42)

        self.assertNotEqual(start, goal)

        for row, col in (start, goal):
            self.assertGreater(row, 0)
            self.assertLess(row, len(grid) - 1)
            self.assertGreater(col, 0)
            self.assertLess(col, len(grid[0]) - 1)
            self.assertEqual(grid[row][col], 0)

    def test_zero_obstacle_ratio_creates_no_interior_obstacles(self):
        grid, _, _ = generate_test_environment(6, 7, 0, 42)

        for row in range(1, len(grid) - 1):
            for col in range(1, len(grid[0]) - 1):
                self.assertEqual(grid[row][col], 0)

    def test_full_obstacle_ratio_blocks_all_other_interior_cells(self):
        grid, start, goal = generate_test_environment(6, 7, 1, 42)

        for row in range(1, len(grid) - 1):
            for col in range(1, len(grid[0]) - 1):
                if (row, col) in (start, goal):
                    self.assertEqual(grid[row][col], 0)
                else:
                    self.assertEqual(grid[row][col], 1)

    def test_invalid_dimensions_raise_value_error(self):
        invalid_dimensions = [
            (2, 5),
            (5, 2),
            (3, 3),
            (True, 5),
            (5, 3.5),
        ]

        for rows, cols in invalid_dimensions:
            with self.subTest(rows=rows, cols=cols):
                with self.assertRaises(ValueError):
                    generate_test_environment(rows, cols, 0.2, 42)

    def test_invalid_obstacle_ratios_raise_value_error(self):
        invalid_ratios = [
            -0.1, 1.1, float("nan"), float("inf"), True, None, "abc"
        ]

        for ratio in invalid_ratios:
            with self.subTest(ratio=ratio):
                with self.assertRaises(ValueError):
                    generate_test_environment(6, 7, ratio, 42)

    def test_generator_does_not_change_global_random_state(self):
        random.seed(123)
        state_before = random.getstate()

        generate_test_environment(8, 9, 0.4, 42)

        state_after = random.getstate()
        self.assertEqual(state_before, state_after)


if __name__ == "__main__":
    unittest.main()
