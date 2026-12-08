"""Member 4 — Non-blocking plotting utilities.

Read AGENTS.md and docs/PROJECT_GUIDE.md before implementation.
"""


import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap


def _figure_size(rows, cols):
    """Return readable, bounded figure dimensions in inches.

    Small maps receive sufficient space for cell annotations.
    Large maps are capped to avoid excessive rendering memory.
    """
    width = min(12.0, max(6.0, cols * 0.35))
    height = min(12.0, max(5.0, rows * 0.35))

    return width, height

def _prepare_grid_axes(ax, rows, cols, title):
    """Configure axes for an image whose coordinates are (row, column)."""
    ax.set_title(title)
    ax.set_xlabel("Column")
    ax.set_ylabel("Row")
    ax.set_xlim(-0.5, cols - 0.5)
    ax.set_ylim(rows - 0.5, -0.5)
    ax.set_xticks(np.arange(cols))
    ax.set_yticks(np.arange(rows))

    # Grid lines are useful for small maps but clutter large maps.
    if rows * cols <= 400:
        ax.set_xticks(np.arange(-0.5, cols, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, rows, 1), minor=True)
        ax.grid(which="minor", color="lightgray", linewidth=0.5)
    else:
        ax.set_xticks([])
        ax.set_yticks([])

    ax.set_aspect("equal")


def _draw_environment(ax, grid):
    """Draw free cells, obstacles and the goal."""
    colors = ["white", "#333333", "#35a853"]
    cmap = ListedColormap(colors)
    norm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5], cmap.N)

    image = ax.imshow(
        grid,
        cmap=cmap,
        norm=norm,
        interpolation="nearest",
        origin="upper",
    )

    rows, cols = grid.shape
    _prepare_grid_axes(ax, rows, cols, "Environment")
    return image


def plot_environment(grid, start, goal):
    """Return a Matplotlib Figure showing the environment.

    Grid and coordinates use internal 0-based (row, column) indexing.
    """
    grid = np.asarray(grid)

    if grid.ndim != 2 or grid.size == 0:
        raise ValueError("grid must be a nonempty 2D array")

    fig, ax = plt.subplots(
        figsize=_figure_size(*grid.shape)
    )

    _draw_environment(ax, grid)

    start_row, start_col = start
    goal_row, goal_col = goal

    ax.scatter(
        start_col, start_row,
        marker="o", s=100, color="dodgerblue",
        edgecolors="black", label="Start", zorder=3,
    )
    ax.scatter(
        goal_col, goal_row,
        marker="*", s=180, color="yellow",
        edgecolors="black", label="Goal", zorder=4,
    )

    ax.set_title("Environment — Start and Goal")
    ax.legend(loc="upper right")
    fig.tight_layout()
    return fig


def plot_value_map(value_map):
    """Return a Matplotlib Figure displaying wavefront distance labels.

    Small maps (up to 400 cells) are annotated with their cell values.
    """
    values = np.asarray(value_map)

    if values.ndim != 2 or values.size == 0:
        raise ValueError("value_map must be a nonempty 2D array")

    max_value = max(2, int(np.max(values)))

    # Values 0, 1 and 2 have special meanings:
    # 0 = unreachable, 1 = obstacle, 2 = goal.
    colors = ["white", "#333333", "#35a853"]

    if max_value >= 3:
        gradient = plt.cm.viridis(
            np.linspace(0.15, 0.95, max_value - 2)
        )
        colors.extend(gradient)

    cmap = ListedColormap(colors)
    norm = BoundaryNorm(
        np.arange(-0.5, max_value + 1.5, 1),
        cmap.N,
    )

    rows, cols = values.shape
    fig, ax = plt.subplots(
        figsize=_figure_size(rows, cols)
    )

    image = ax.imshow(
        values,
        cmap=cmap,
        norm=norm,
        interpolation="nearest",
        origin="upper",
    )

    _prepare_grid_axes(ax, rows, cols, "Wavefront Value Map")

    if values.size <= 400:
        for row in range(rows):
            for col in range(cols):
                value = int(values[row, col])

                if value == 1:
                    continue

                # Choose text color using the actual background.
                red, green, blue, _ = cmap(norm(value))

                brightness = (
                    0.299 * red
                    + 0.587 * green
                    + 0.114 * blue
                )

                text_color = (
                    "black" if brightness > 0.5 else "white"
                )
                ax.text(
                    col, row, str(value),
                    ha="center", va="center",
                    fontsize=8, color=text_color,
                )

    colorbar = fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    colorbar.set_label("Wavefront value")
    fig.tight_layout()
    return fig


def plot_trajectory(grid, trajectory):
    """Return a Matplotlib Figure showing an internal-coordinate path.

    An empty trajectory is displayed with a clear no-path message.
    """
    grid = np.asarray(grid)

    if grid.ndim != 2 or grid.size == 0:
        raise ValueError("grid must be a nonempty 2D array")

    fig, ax = plt.subplots(
        figsize=_figure_size(*grid.shape)
    )

    _draw_environment(ax, grid)

    if len(trajectory) == 0:
        ax.text(
            0.5, 0.5,
            "No path exists between the start and goal.",
            transform=ax.transAxes,
            ha="center", va="center",
            fontsize=12, color="red",
            bbox={"facecolor": "white", "alpha": 0.85},
        )
        ax.set_title("Trajectory — No Path Found")
    else:
        path = np.asarray(trajectory, dtype=int)

        if path.ndim != 2 or path.shape[1] != 2:
            raise ValueError(
                "trajectory must contain (row, column) coordinate pairs"
            )

        rows = path[:, 0]
        cols = path[:, 1]

        ax.plot(
            cols, rows,
            color="red", linewidth=2,
            marker="o", markersize=3,
            label="Optimal trajectory",
            zorder=3,
        )

        ax.scatter(
            cols[0], rows[0],
            color="dodgerblue", edgecolors="black",
            s=100, label="Start", zorder=4,
        )
        ax.scatter(
            cols[-1], rows[-1],
            color="yellow", edgecolors="black",
            marker="*", s=180, label="Goal", zorder=5,
        )

        ax.set_title(
            f"Optimal Trajectory — {len(trajectory) - 1} moves"
        )
        ax.legend(loc="upper right")

    fig.tight_layout()
    return fig
