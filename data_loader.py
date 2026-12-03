
"""Member 1 — Load the supplied environments.

Read AGENTS.md and docs/PROJECT_GUIDE.md before implementation.
"""

from pathlib import Path

from scipy.io import loadmat

from grid import copy_map, validate_map


def load_example_map():
    """Read data/example_map.txt relative to this module."""

    file_path = (
        Path(__file__).resolve().parent
        / "data"
        / "example_map.txt"
    )

    try:
        # Read one whitespace-separated row per line.
        grid = [
            [int(token) for token in line.split()]
            for line in file_path.read_text(
                encoding="utf-8"
            ).splitlines()
        ]

        # Validate the map structure and cell codes.
        validate_map(grid)

    except ValueError as exc:
        raise ValueError(
            f"Invalid example map in {file_path}: {exc}"
        ) from exc

    return copy_map(grid)


def load_maze(file_path):
    """Load MAT variable map and return validated Python integer grid."""

    # Read only the required MATLAB variable.
    contents = loadmat(
        str(file_path),
        variable_names=["map"],
    )

    # Ensure the required variable exists.
    if "map" not in contents:
        raise ValueError(
            f"MAT file {file_path} does not contain variable 'map'"
        )

    grid = contents["map"]

    try:
        # Validate before converting to Python integers.
        validate_map(grid)

    except ValueError as exc:
        raise ValueError(
            f"Invalid MAT map in {file_path}: {exc}"
        ) from exc

    # Avoid fixed-width NumPy integer overflow.
    return copy_map(grid)
