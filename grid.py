
"""Member 1 — Implicit grid graph and shared coordinate operations.

Read AGENTS.md and docs/PROJECT_GUIDE.md before implementation.
"""

from collections.abc import Sequence

import numpy as np


# Shared movement priority: do not change ordering.
DIRECTIONS = (
    (-1, 0),   # Up
    (0, 1),    # Right
    (1, 0),    # Down
    (0, -1),   # Left
    (-1, 1),   # Upper right
    (1, 1),    # Lower right
    (1, -1),   # Lower left
    (-1, -1),  # Upper left
)


def _is_integer(value):
    """Accept Python and NumPy integers, but not booleans."""
    return (
        isinstance(value, (int, np.integer))
        and not isinstance(value, (bool, np.bool_, np.timedelta64))
    )


def _is_sequence(value, ndim):
    """Check array dimensionality or a non-text sequence."""
    if isinstance(value, np.ndarray):
        return value.ndim == ndim

    return (
        isinstance(value, Sequence)
        and not isinstance(value, (str, bytes, bytearray))
    )


def _scan_map(grid):
    """Validate the map and locate the unique goal."""

    # Check that the map is nonempty and two-dimensional.
    if not _is_sequence(grid, 2) or len(grid) == 0:
        raise ValueError(
            "Map must be a nonempty rectangular 2D sequence"
        )

    if not _is_sequence(grid[0], 1) or len(grid[0]) == 0:
        raise ValueError("Map rows must be nonempty sequences")

    cols = len(grid[0])
    goal = None

    # Visit every cell in the map.
    for row in range(len(grid)):
        current = grid[row]

        # All rows must have the same number of columns.
        if not _is_sequence(current, 1) or len(current) != cols:
            raise ValueError(
                f"Map row {row} must contain {cols} cells"
            )

        for col in range(cols):
            cell = current[col]

            # Only integer codes 0, 1 and 2 are allowed.
            if not _is_integer(cell) or cell not in (0, 1, 2):
                raise ValueError(
                    f"Invalid cell at ({row}, {col}): "
                    "expected integer 0, 1 or 2"
                )

            # Locate the goal and reject multiple goals.
            if cell == 2:
                if goal is not None:
                    raise ValueError(
                        "Map must contain exactly one goal (2)"
                    )

                goal = (row, col)

    # A valid map must contain one goal.
    if goal is None:
        raise ValueError("Map must contain exactly one goal (2)")

    return goal


def validate_map(grid):
    """Validate original map; return None or raise ValueError."""
    _scan_map(grid)


def validate_start(grid, start):
    """Validate internal 0-based start on a validated grid."""

    if not _is_sequence(start, 1) or len(start) != 2:
        raise ValueError(
            "Start must contain exactly two integer coordinates"
        )

    row, col = start

    # Coordinates must be integers, not floats or booleans.
    if not _is_integer(row) or not _is_integer(col):
        raise ValueError(
            "Start coordinates must be integers (not booleans)"
        )

    # Check boundaries before accessing the map.
    if not (0 <= row < len(grid) and 0 <= col < len(grid[0])):
        raise ValueError("Start is outside the map")

    # The start cannot occupy an obstacle.
    if grid[row][col] == 1:
        raise ValueError("Start cannot be an obstacle")


def find_goal(grid):
    """Return unique internal goal (row, col)."""
    return _scan_map(grid)


def get_neighbors(row, col, rows, cols):
    """Return in-bounds neighbors in the agreed direction order."""

    neighbors = []

    # Convert NumPy integers before coordinate arithmetic.
    row, col = int(row), int(col)

    for dr, dc in DIRECTIONS:
        nr = row + dr
        nc = col + dc

        # Include only coordinates inside the grid.
        if 0 <= nr < rows and 0 <= nc < cols:
            neighbors.append((nr, nc))

    return neighbors


def copy_map(grid):
    """Return independent nested lists of Python integers."""

    return [[int(cell) for cell in row] for row in grid]
