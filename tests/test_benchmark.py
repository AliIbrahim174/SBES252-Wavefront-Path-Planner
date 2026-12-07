
"""Member 4 — Focused tests for planner benchmarking."""

import unittest
from unittest.mock import patch

from benchmark import benchmark_planner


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
        # Simulate controlled clock readings:
        # warm-up is excluded; measured durations are 0.3, 0.1, 0.2.
        clock_values = [10.0, 10.3, 20.0, 20.1, 30.0, 30.2]

        with patch(
            "benchmark.time.perf_counter",
            side_effect=clock_values,
        ):
            result = benchmark_planner(self.grid, 4, 2)

        self.assertEqual(result["runs_seconds"], [0.3, 0.1, 0.2])
        self.assertAlmostEqual(result["runtime_seconds"], 0.2)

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


if __name__ == "__main__":
    unittest.main()
