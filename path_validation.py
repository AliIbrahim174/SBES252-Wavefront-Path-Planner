"""Member 3 — Independent trajectory validation.

This module checks a candidate path without calling the extraction code.
It assumes the value map is correct; run validate_value_map first if unsure.
"""

import numpy as np

from grid import get_neighbors


def _is_coordinate(value):
    """Accept Python and NumPy integers, but not booleans or durations."""
    return (
        isinstance(value, (int, np.integer))
        and not isinstance(
            value, (bool, np.bool_, np.timedelta64)
        )
    )


def _is_cell(cell):
    """Check that cell is a pair of integer coordinates."""
    return (
        isinstance(cell, (tuple, list))
        and len(cell) == 2
        and _is_coordinate(cell[0])
        and _is_coordinate(cell[1])
    )


def validate_trajectory(grid, value_map, trajectory, start, goal):
    """Return bool; trajectory and endpoints are internal 0-based."""
    if not isinstance(trajectory, (list, tuple)):
        return False

    start = (int(start[0]), int(start[1]))
    goal = (int(goal[0]), int(goal[1]))
    start_value = value_map[start[0]][start[1]]

    # An empty path is correct only when the start is unreachable.
    if len(trajectory) == 0:
        return start_value == 0

    # A shortest path has L = start_value - 2 moves, so L + 1 cells.
    # (An unreachable start has value 0 and can never satisfy this.)
    if len(trajectory) != start_value - 1:
        return False

    rows, cols = len(grid), len(grid[0])
    previous = None

    for cell in trajectory:
        if not _is_cell(cell):
            return False

        row, col = int(cell[0]), int(cell[1])

        # Bounds are checked before indexing: negative indexes would wrap.
        if not (0 <= row < rows and 0 <= col < cols):
            return False
        if grid[row][col] == 1:
            return False

        if previous is not None:
            # One legal 8-direction move (this also rejects standing still).
            if (row, col) not in get_neighbors(previous[0], previous[1], rows, cols):
                return False
            # Strict descent by 1; it also means no cell can repeat.
            if value_map[row][col] != value_map[previous[0]][previous[1]] - 1:
                return False

        previous = (row, col)

    first = (int(trajectory[0][0]), int(trajectory[0][1]))
    return first == start and previous == goal and value_map[goal[0]][goal[1]] == 2


def calculate_path_length(trajectory):
    """Return number of moves, or None for empty path."""
    if len(trajectory) == 0:
        return None
    return len(trajectory) - 1
