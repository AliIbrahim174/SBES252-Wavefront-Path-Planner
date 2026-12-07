"""Member 4 — Planner performance benchmarking."""

import statistics
import time

from planner import planner


def benchmark_planner(grid, start_row, start_column):
    """Run the planner three times and report median execution time."""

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