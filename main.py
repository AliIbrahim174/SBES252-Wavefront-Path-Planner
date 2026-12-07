
"""Member 4 — Main demonstrations for the Wavefront Path Planner.

Runs the official small example and large maze, validates planner outputs,
and saves environment, value-map, and trajectory figures.
"""

from pathlib import Path

import matplotlib.pyplot as plt

from benchmark import benchmark_planner
from data_loader import load_example_map, load_maze
from grid import find_goal
from path_validation import calculate_path_length, validate_trajectory
from planner import planner
from value_map_validation import validate_value_map
from visualization import (
    plot_environment,
    plot_trajectory,
    plot_value_map,
)


# Resolve all project paths relative to this file.
PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
RESULTS_DIR = PROJECT_DIR / "results"

MAZE_FILE = DATA_DIR / "maze.mat"


# Reference results specified in the project guide.
EXPECTED_RESULTS = {
    "small": {
        "start": (13, 2),
        "goal": (3, 18),
        "start_value": 21,
        "path_moves": 19,
        "max_value": 21,
        "unreachable_free_cells": 0,
    },
    "large": {
        "start": (45, 4),
        "goal": (5, 150),
        "start_value": 2235,
        "path_moves": 2233,
        "trajectory_points": 2234,
        "max_value": 2286,
        "unreachable_free_cells": 0,
    },
}


def _ensure_results_directory():
    """Create the results directory if it does not already exist."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def _save_figure(figure, filename):
    """Save a figure and close it to release memory."""
    output_path = RESULTS_DIR / filename

    try:
        figure.savefig(
            output_path,
            dpi=200,
            bbox_inches="tight",
        )
    finally:
        plt.close(figure)

    print(f"Saved figure: {output_path.relative_to(PROJECT_DIR)}")


def _run_validator(name, validator, *args):
    """Run a validator and handle both boolean and exception-based results."""
    try:
        result = validator(*args)

        if result is False:
            print(f"{name}: FAILED")
            raise RuntimeError(f"{name} returned False.")

        print(f"{name}: PASSED")
        return True

    except Exception as error:
        print(f"{name}: FAILED — {error}")
        raise RuntimeError(f"{name} validation failed.") from error


def _count_unreachable_free_cells(grid, value_map):
    """Count free cells that the wavefront could not reach."""
    return sum(
        1
        for row_index, row in enumerate(grid)
        for column_index, cell in enumerate(row)
        if cell == 0 and value_map[row_index][column_index] == 0
    )


def _run_reference_checks(
    name,
    expected,
    grid,
    value_map,
    goal,
    start,
    path_moves,
    trajectory,
):
    """Compare the demonstration results with the project guide."""
    actual = {
        "start": (start[0] + 1, start[1] + 1),
        "goal": (goal[0] + 1, goal[1] + 1),
        "start_value": value_map[start[0]][start[1]],
        "path_moves": path_moves,
        "max_value": max(max(row) for row in value_map),
        "unreachable_free_cells": _count_unreachable_free_cells(
            grid, value_map
        ),
    }

    if "trajectory_points" in expected:
        actual["trajectory_points"] = len(trajectory)

    print("\nReference checks:")

    for key, expected_value in expected.items():
        actual_value = actual[key]
        status = "PASS" if actual_value == expected_value else "FAIL"

        print(
            f"  {key}: {actual_value} "
            f"(expected {expected_value}) — {status}"
        )

        if actual_value != expected_value:
            raise RuntimeError(
                f"{name} reference check failed for {key}: "
                f"expected {expected_value}, got {actual_value}."
            )


def _run_demonstration(
    name,
    grid,
    public_start,
    expected,
    filename_prefix,
):
    """Run planning, validation, reporting, and visualization for one map."""

    if not grid or not grid[0]:
        raise ValueError(f"{name}: the loaded grid is empty.")

    rows = len(grid)
    cols = len(grid[0])

    if any(len(row) != cols for row in grid):
        raise ValueError(f"{name}: the grid is not rectangular.")

    # Convert public 1-based coordinates to internal 0-based coordinates.
    start = (public_start[0] - 1, public_start[1] - 1)
    goal = find_goal(grid)

    print("\n" + "=" * 60)
    print(f"{name.upper()} DEMONSTRATION")
    print("=" * 60)

    # Run the actual planner using its public 1-based interface.
    value_map, public_trajectory = planner(
        grid,
        public_start[0],
        public_start[1],
    )

    # Convert the returned public trajectory to internal coordinates.
    internal_trajectory = [
        (row - 1, column - 1)
        for row, column in public_trajectory
    ]

    # Validate the generated value map and trajectory.
    _run_validator(
        "Value-map validation",
        validate_value_map,
        grid,
        value_map,
    )

    _run_validator(
        "Trajectory validation",
        validate_trajectory,
        grid,
        value_map,
        internal_trajectory,
        start,
        goal,
    )

    path_moves = calculate_path_length(internal_trajectory)

    # Report the main experiment results.
    print(f"\nGrid dimensions: {rows} x {cols}")
    print(f"Total cells: {rows * cols}")
    print(f"Start (public coordinates): {public_start}")
    print(f"Goal (public coordinates): ({goal[0] + 1}, {goal[1] + 1})")
    print(f"Start value: {value_map[start[0]][start[1]]}")
    print(f"Maximum value in map: {max(max(row) for row in value_map)}")
    print(f"Reachable cells: {sum(v >= 2 for row in value_map for v in row)}")
    print(
        "Unreachable free cells: "
        f"{_count_unreachable_free_cells(grid, value_map)}"
    )
    print(f"Path moves: {path_moves}")
    print(f"Trajectory points: {len(internal_trajectory)}")

    _run_reference_checks(
        name,
        expected,
        grid,
        value_map,
        goal,
        start,
        path_moves,
        internal_trajectory,
    )

    # Generate and save the three required visualizations.
    environment_figure = plot_environment(grid, start, goal)
    _save_figure(
        environment_figure,
        f"{filename_prefix}_environment.png",
    )

    value_figure = plot_value_map(value_map)
    _save_figure(
        value_figure,
        f"{filename_prefix}_value_map.png",
    )

    trajectory_figure = plot_trajectory(
        grid,
        internal_trajectory,
    )
    _save_figure(
        trajectory_figure,
        f"{filename_prefix}_trajectory.png",
    )

    print(f"\n{name} demonstration completed successfully.")


def run_small_example():
    """Run the official small example map."""
    _ensure_results_directory()

    grid = load_example_map()

    _run_demonstration(
        name="Small example",
        grid=grid,
        public_start=EXPECTED_RESULTS["small"]["start"],
        expected=EXPECTED_RESULTS["small"],
        filename_prefix="small",
    )


def run_big_maze():
    """Run the official large maze from data/maze.mat."""
    _ensure_results_directory()

    if not MAZE_FILE.is_file():
        raise FileNotFoundError(
            f"Large maze file was not found: {MAZE_FILE}\n"
            "Expected the file at data/maze.mat."
        )

    grid = load_maze(MAZE_FILE)

    _run_demonstration(
        name="Large maze",
        grid=grid,
        public_start=EXPECTED_RESULTS["large"]["start"],
        expected=EXPECTED_RESULTS["large"],
        filename_prefix="big_maze",
    )


if __name__ == "__main__":
    run_small_example()
    run_big_maze()
