"""Member 4 — Planner performance benchmarking."""

import statistics
import time

from planner import planner


def benchmark_planner(grid, start_row, start_column):
    """Measure planner runtime over three runs and report the median.

    The warm-up and all three measured calls use the same input. Only the
    planner call is timed; peak_memory_bytes is None because memory is not
    measured separately, avoiding memory-instrumentation overhead in timing.
    """

    # Warm-up run (not included in measurements).
    planner(grid, start_row, start_column)

    runs_seconds = []

    for _ in range(3):
        start_time = time.perf_counter()

        value_map, trajectory = planner(
            grid, start_row, start_column
        )

        elapsed = time.perf_counter() - start_time
        runs_seconds.append(elapsed)

    rows = len(grid)
    cols = len(grid[0])

    reachable_cells = sum(
        1
        for row in value_map
        for value in row
        if value >= 2
    )

    path_moves = (
        len(trajectory) - 1
        if trajectory
        else None
    )

    return {
        "rows": rows,
        "cols": cols,
        "cells": rows * cols,
        "reachable_cells": reachable_cells,
        "path_moves": path_moves,
        "runtime_seconds": statistics.median(runs_seconds),
        "runs_seconds": runs_seconds,
        "peak_memory_bytes": None,
    }