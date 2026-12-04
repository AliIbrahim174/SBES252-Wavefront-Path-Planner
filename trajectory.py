"""Member 3 — Optimal trajectory extraction.

All coordinates here are internal 0-based (row, col) tuples. The value map
uses 1 = obstacle, 2 = goal, 0 = unreachable free cell, and
v >= 3 = a cell that is v - 2 moves away from the goal.
"""

from grid import get_neighbors


def extract_trajectory(value_map, start, goal):
    """Return internal 0-based path, endpoints included; [] if unreachable.

    Raise ValueError if the value map is corrupted so that no complete
    descending path leads from start to goal. The value map is not modified.
    """
    current = (int(start[0]), int(start[1]))
    goal = (int(goal[0]), int(goal[1]))

    # The wavefront never reached the start, so no path exists.
    if value_map[current[0]][current[1]] == 0:
        return []

    path = [current]

    # Every step lowers the label by exactly 1, so this loop must end.
    while current != goal:
        # Only the goal may carry the label 2.
        if value_map[current[0]][current[1]] == 2:
            raise ValueError(f"Corrupted value map: non-goal cell {current} has value 2")

        next_cell = select_next_cell(value_map, current)
        if next_cell is None:
            raise ValueError(f"Corrupted value map: no descending neighbor from {current}")

        current = next_cell
        path.append(current)

    if value_map[goal[0]][goal[1]] != 2:
        raise ValueError(f"Corrupted value map: goal {goal} does not have value 2")

    return path


def select_next_cell(value_map, current_cell):
    """Return first valid neighbor with value current-1 and >=2, or None."""
    row, col = current_cell
    target = value_map[row][col] - 1

    # Labels below 2 are unvisited cells (0) or obstacles (1): never a move.
    if target < 2:
        return None

    # get_neighbors keeps the official priority order, so the first match
    # is the tie-break winner.
    for next_row, next_col in get_neighbors(row, col, len(value_map), len(value_map[0])):
        if value_map[next_row][next_col] == target:
            return (next_row, next_col)

    return None
