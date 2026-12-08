
"""Member 4 — Focused tests for visualization utilities."""

import unittest

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from visualization import (
    plot_environment,
    plot_value_map,
    plot_trajectory,
)


class TestVisualization(unittest.TestCase):

    def setUp(self):
        self.grid = [
            [1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1],
            [1, 0, 1, 0, 1],
            [1, 0, 2, 0, 1],
            [1, 1, 1, 1, 1],
        ]

        self.value_map = [
            [1, 1, 1, 1, 1],
            [1, 5, 4, 5, 1],
            [1, 4, 1, 4, 1],
            [1, 3, 2, 3, 1],
            [1, 1, 1, 1, 1],
        ]

        self.start = (1, 1)
        self.goal = (3, 2)

        self.path = [
            (1, 1),
            (2, 1),
            (3, 2),
        ]

    def tearDown(self):
        plt.close("all")

    def test_environment_returns_figure_with_correct_dimensions(self):
        fig = plot_environment(
            self.grid, self.start, self.goal
        )

        self.assertIsInstance(fig, matplotlib.figure.Figure)

        ax = fig.axes[0]
        self.assertEqual(ax.images[0].get_array().shape, (5, 5))
        self.assertEqual(ax.get_aspect(), 1.0)

    def test_environment_uses_upper_origin(self):
        fig = plot_environment(
            self.grid, self.start, self.goal
        )

        self.assertTrue(fig.axes[0].yaxis_inverted())

    def test_environment_marks_start_and_goal_coordinates(self):
        fig = plot_environment(
            self.grid, self.start, self.goal
        )

        ax = fig.axes[0]

        self.assertEqual(len(ax.collections), 2)

        start_offsets = ax.collections[0].get_offsets()
        goal_offsets = ax.collections[1].get_offsets()

        np.testing.assert_array_equal(
            start_offsets[0], [1, 1]
        )
        np.testing.assert_array_equal(
            goal_offsets[0], [2, 3]
        )

    def test_environment_preserves_obstacles_and_goal(self):
        fig = plot_environment(
            self.grid, self.start, self.goal
        )

        rendered = np.asarray(
            fig.axes[0].images[0].get_array()
        )

        np.testing.assert_array_equal(
            rendered, np.asarray(self.grid)
        )

    def test_value_map_returns_figure_with_correct_dimensions(self):
        fig = plot_value_map(self.value_map)

        self.assertIsInstance(fig, matplotlib.figure.Figure)

        rendered = np.asarray(
            fig.axes[0].images[0].get_array()
        )

        self.assertEqual(rendered.shape, (5, 5))
        np.testing.assert_array_equal(
            rendered, np.asarray(self.value_map)
        )

    def test_small_value_map_contains_cell_annotations(self):
        fig = plot_value_map(self.value_map)

        ax = fig.axes[0]

        expected = sum(
            value != 1
            for row in self.value_map
            for value in row
        )

        self.assertEqual(len(ax.texts), expected)

    def test_large_value_map_omits_cell_annotations(self):
        large_map = np.full((25, 25), 3, dtype=int)
        large_map[0, 0] = 2

        fig = plot_value_map(large_map)

        self.assertEqual(len(fig.axes[0].texts), 0)

    def test_value_map_has_labeled_colorbar(self):
        fig = plot_value_map(self.value_map)

        self.assertGreaterEqual(len(fig.axes), 2)
        self.assertEqual(
            fig.axes[1].get_ylabel(),
            "Wavefront value",
        )

    def test_trajectory_returns_figure(self):
        fig = plot_trajectory(self.grid, self.path)

        self.assertIsInstance(fig, matplotlib.figure.Figure)

    def test_trajectory_uses_correct_coordinates(self):
        fig = plot_trajectory(self.grid, self.path)

        ax = fig.axes[0]
        line = ax.lines[0]

        np.testing.assert_array_equal(
            line.get_xdata(), [1, 1, 2]
        )
        np.testing.assert_array_equal(
            line.get_ydata(), [1, 2, 3]
        )

    def test_trajectory_marks_start_and_goal(self):
        fig = plot_trajectory(self.grid, self.path)
        ax = fig.axes[0]
        self.assertEqual(len(ax.collections), 2)
        start_offsets = ax.collections[0].get_offsets()
        goal_offsets = ax.collections[1].get_offsets()
        np.testing.assert_array_equal(start_offsets[0], [1, 1])
        np.testing.assert_array_equal(goal_offsets[0], [2, 3])

    def test_trajectory_title_reports_number_of_moves(self):
        fig = plot_trajectory(self.grid, self.path)

        self.assertIn("2 moves", fig.axes[0].get_title())

    def test_empty_trajectory_displays_no_path_message(self):
        fig = plot_trajectory(self.grid, [])

        ax = fig.axes[0]

        self.assertIn("No Path Found", ax.get_title())

        messages = [
            item.get_text() for item in ax.texts
        ]

        self.assertTrue(
            any("No path exists" in message for message in messages)
        )

    def test_invalid_environment_raises_value_error(self):
        with self.assertRaises(ValueError):
            plot_environment([], (0, 0), (0, 1))

    def test_invalid_value_map_raises_value_error(self):
        with self.assertRaises(ValueError):
            plot_value_map([])

    def test_invalid_trajectory_shape_raises_value_error(self):
        with self.assertRaises(ValueError):
            plot_trajectory(self.grid, [(1, 1, 2)])

    def test_large_figures_have_bounded_dimensions(self):
        grid = np.zeros((242, 242), dtype=int)
        grid[0, 0] = 2

        values = np.full((242, 242), 3, dtype=int)
        values[0, 0] = 2

        figures = [
            plot_environment(
                grid, (1, 1), (0, 0)
            ),
            plot_value_map(values),
            plot_trajectory(
                grid, [(1, 1), (0, 0)]
            ),
        ]

        for figure in figures:
            with self.subTest(
                title=figure.axes[0].get_title()
            ):
                width, height = figure.get_size_inches()

                self.assertLessEqual(width, 12.0)
                self.assertLessEqual(height, 12.0)

                self.assertEqual(
                    figure.axes[0].get_aspect(),
                    1.0,
                )

                self.assertEqual(
                    figure.axes[0].images[0].origin,
                    "upper",
                )

    def test_small_figures_preserve_readable_dimensions(self):
        figure = plot_environment(
            self.grid,
            self.start,
            self.goal,
        )

        width, height = figure.get_size_inches()

        self.assertGreaterEqual(width, 6.0)
        self.assertGreaterEqual(height, 5.0)

    def test_singleton_trajectory_reports_zero_moves(self):
        figure = plot_trajectory(
            [[2]],
            [(0, 0)],
        )

        ax = figure.axes[0]

        self.assertIn("0 moves", ax.get_title())

        np.testing.assert_array_equal(
            ax.lines[0].get_xdata(),
            [0],
        )

        np.testing.assert_array_equal(
            ax.lines[0].get_ydata(),
            [0],
        )

    def test_plotting_does_not_modify_inputs(self):
        original_grid = [
            row[:] for row in self.grid
        ]

        original_values = [
            row[:] for row in self.value_map
        ]

        original_path = self.path[:]

        plot_environment(
            self.grid,
            self.start,
            self.goal,
        )

        plot_value_map(self.value_map)
        plot_trajectory(self.grid, self.path)

        self.assertEqual(
            self.grid, original_grid
        )

        self.assertEqual(
            self.value_map, original_values
        )

        self.assertEqual(
            self.path, original_path
        )


if __name__ == "__main__":
    unittest.main()
