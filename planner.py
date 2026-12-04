
"""Member 1 — Public wavefront planner and coordinate conversion."""

from grid import _is_integer, find_goal, validate_map, validate_start
from trajectory import extract_trajectory
from wavefront import generate_value_map


def planner(map, start_row, start_column):
    """Return (value_map, trajectory) using public 1-based coordinates."""

    # Validate the original environment before indexing any cell.
    validate_map(map)

    # Check types before conversion: int() alone would truncate floats.
    if not (_is_integer(start_row) and _is_integer(start_column)):
        raise ValueError("Start coordinates must be integers (not booleans)")

    # Convert to Python integers before subtraction to avoid unsigned overflow.
    start = (int(start_row) - 1, int(start_column) - 1)
    validate_start(map, start)

    # Locate the unique goal in internal 0-based coordinates.
    goal = find_goal(map)

    # M2: propagate from the goal over the entire reachable region.
    value_map = generate_value_map(map, goal)

    # M3: extract the deterministic optimal internal path.
    internal_path = extract_trajectory(value_map, start, goal)

    # Convert only the path coordinates back to public 1-based lists.
    trajectory = [[row + 1, col + 1] for row, col in internal_path]

    return value_map, trajectory
