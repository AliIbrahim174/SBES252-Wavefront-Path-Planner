"""Member 3 — Optimal trajectory extraction.

Read AGENTS.md and docs/PROJECT_GUIDE.md before implementation.
"""


def extract_trajectory(value_map, start, goal):
    """Return internal 0-based path, endpoints included; [] if unreachable."""
    raise NotImplementedError("M3: implement extract_trajectory")


def select_next_cell(value_map, current_cell):
    """Return first valid neighbor with value current-1 and >=2, or None."""
    raise NotImplementedError("M3: implement select_next_cell")
