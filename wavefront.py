"""Member 2 — BFS wavefront propagation from the goal.

Read AGENTS.md and docs/PROJECT_GUIDE.md before implementation.
"""

from grid import copy_map, get_neighbors
from queue_structure import Queue


def generate_value_map(grid, goal):
    """Return complete independent value map; goal is 0-based."""
    value_map = copy_map(grid)
    rows = len(value_map)
    cols = len(value_map[0])

    goal_row, goal_col = goal
    value_map[goal_row][goal_col] = 2
    frontier = Queue(rows * cols)
    frontier.enqueue(goal)

    while not frontier.is_empty():
        row, col = frontier.dequeue()
        next_value = value_map[row][col] + 1

        for neighbor_row, neighbor_col in get_neighbors(row, col, rows, cols):
            if value_map[neighbor_row][neighbor_col] == 0:
                # Mark on discovery so each free cell enters the queue once.
                value_map[neighbor_row][neighbor_col] = next_value
                frontier.enqueue((neighbor_row, neighbor_col))

    return value_map
