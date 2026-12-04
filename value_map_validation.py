"""Member 3 — Independent value map verification.

The map is checked with local rules on each cell and its neighbors. No BFS,
queue or visited matrix is used, so it cannot repeat a bug of the wavefront.
"""

from grid import get_neighbors


def validate_value_map(grid, value_map):
    """Return bool using local distance invariants, not production BFS.

    grid is a valid original map; value_map is the candidate output.
    """
    if not _matches_grid(grid, value_map):
        return False

    rows, cols = len(grid), len(grid[0])

    for row in range(rows):
        for col in range(cols):
            value = value_map[row][col]

            # Obstacles (1) and unreached cells (0) are covered from the
            # reached side below.
            if value < 2:
                continue

            has_parent = value == 2  # the goal needs no parent

            for next_row, next_col in get_neighbors(row, col, rows, cols):
                other = value_map[next_row][next_col]

                # A free cell next to a reached cell must also be reached.
                if other == 0:
                    return False

                if other >= 2:
                    # One move changes the distance by at most 1.
                    if abs(value - other) > 1:
                        return False
                    if other == value - 1:
                        has_parent = True

            # Every reached non-goal cell needs a neighbor one step closer.
            if not has_parent:
                return False

    return True


def _matches_grid(grid, value_map):
    """Check shape, cell types and preservation of the original map."""
    if not isinstance(value_map, list) or len(value_map) != len(grid):
        return False

    for row in range(len(grid)):
        values = value_map[row]
        if not isinstance(values, list) or len(values) != len(grid[row]):
            return False

        for col in range(len(values)):
            value = values[col]

            # Exact Python integers only; bool is a subclass of int.
            if not isinstance(value, int) or isinstance(value, bool):
                return False

            original = grid[row][col]
            if original == 0:
                # Free cell: unreachable (0) or reached (3 or more).
                if value != 0 and value < 3:
                    return False
            elif value != original:
                # Obstacle (1) and goal (2) must be unchanged.
                return False

    return True
