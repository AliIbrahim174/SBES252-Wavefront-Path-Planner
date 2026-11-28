"""Member 1 — Implicit grid graph and shared coordinate operations.

Read AGENTS.md and docs/PROJECT_GUIDE.md before implementation.
"""

# Shared contract: do not change ordering.
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))


def validate_map(grid):
    """Validate original map; return None or raise ValueError."""
    raise NotImplementedError("M1: implement validate_map")


def validate_start(grid, start):
    """Validate internal 0-based start; return None or raise ValueError."""
    raise NotImplementedError("M1: implement validate_start")


def find_goal(grid):
    """Return unique internal goal (row, col)."""
    raise NotImplementedError("M1: implement find_goal")


def get_neighbors(row, col, rows, cols):
    """Return in-bounds neighbors in DIRECTIONS order; do not filter obstacles."""
    raise NotImplementedError("M1: implement get_neighbors")


def copy_map(grid):
    """Return independent nested lists of Python integers."""
    raise NotImplementedError("M1: implement copy_map")
