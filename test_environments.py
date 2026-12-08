
"""Member 4 — Reproducible synthetic test environment generation."""

import math
import random


def generate_test_environment(rows, cols, obstacle_ratio, seed):
    """Generate a deterministic grid with a closed obstacle boundary.

    Args:
        rows: Number of grid rows (at least 3).
        cols: Number of grid columns (at least 3).
        obstacle_ratio: Probability of an eligible interior cell
            becoming an obstacle, between 0 and 1 inclusive.
        seed: Seed for the local random number generator.

    Returns:
        (grid, start, goal), where grid is a nested list
        containing exactly one goal marked with 2.
        Start and goal are distinct internal (row, column)
        coordinates, and the start cell remains free.
        
    The outer boundary is always blocked. Start and goal are selected
    before obstacle placement and remain traversable. Disconnected
    environments are allowed.
    """

    # Validate dimensions.
    if (
        isinstance(rows, bool)
        or not isinstance(rows, int)
        or rows < 3
    ):
        raise ValueError("rows must be an integer of at least 3")

    if (
        isinstance(cols, bool)
        or not isinstance(cols, int)
        or cols < 3
    ):
        raise ValueError("cols must be an integer of at least 3")

    # At least two distinct interior cells are needed.
    interior_count = (rows - 2) * (cols - 2)

    if interior_count < 2:
        raise ValueError(
            "Environment must contain at least two interior cells"
        )

    # Validate obstacle probability.
    if isinstance(obstacle_ratio, bool):
        raise ValueError("obstacle_ratio must be between 0 and 1")

    try:
        ratio = float(obstacle_ratio)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "obstacle_ratio must be a number between 0 and 1"
        ) from None

    if not math.isfinite(ratio) or not 0 <= ratio <= 1:
        raise ValueError("obstacle_ratio must be between 0 and 1")

    # A local generator avoids changing global random state.
    rng = random.Random(seed)

    # Create a grid with a completely blocked boundary.
    grid = [
        [1 for _ in range(cols)]
        for _ in range(rows)
    ]

    # Collect all eligible interior positions.
    interior_cells = [
        (row, col)
        for row in range(1, rows - 1)
        for col in range(1, cols - 1)
    ]

    # Choose distinct endpoints before placing obstacles.
    endpoints = rng.sample(interior_cells, 2)
    start, goal = endpoints

    # Initially make every interior cell traversable.
    for row, col in interior_cells:
        grid[row][col] = 0

    # Place obstacles independently in eligible cells.
    # The selected endpoints are always protected.
    for row, col in interior_cells:
        if (row, col) in (start, goal):
            continue

        if rng.random() < ratio:
            grid[row][col] = 1

        # Mark the unique goal using the shared grid contract.
    # The start remains a free cell with value 0.
    grid[goal[0]][goal[1]] = 2

    return grid, start, goal
