
"""Member 1 — tests for the real fixtures and invalid file contents."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from scipy.io import savemat

from data_loader import load_example_map, load_maze
from grid import find_goal


ROOT = Path(__file__).resolve().parents[1]


class DataLoaderTests(unittest.TestCase):

    def test_example_shape_goal_and_codes(self):
        grid = load_example_map()

        self.assertEqual(len(grid), 14)
        self.assertTrue(
            all(len(row) == 20 for row in grid)
        )

        self.assertEqual(find_goal(grid), (2, 17))
        self.assertEqual(grid[12][1], 0)

        self.assertTrue(
            all(
                type(cell) is int and cell in (0, 1, 2)
                for row in grid
                for cell in row
            )
        )

    def test_example_independent_of_working_directory(self):
        expected = load_example_map()
        previous = Path.cwd()

        with TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                self.assertEqual(
                    load_example_map(), expected
                )
            finally:
                os.chdir(previous)

    def test_example_returns_fresh_rows(self):
        first = load_example_map()

        first[0][0] = 0

        self.assertEqual(load_example_map()[0][0], 1)

    def test_original_maze_shape_goal_counts_and_types(self):
        grid = load_maze(ROOT / "data" / "maze.mat")

        self.assertEqual(len(grid), 242)
        self.assertTrue(
            all(len(row) == 242 for row in grid)
        )

        self.assertEqual(find_goal(grid), (4, 149))
        self.assertEqual(grid[44][3], 0)

        counts = [0, 0, 0]

        for row in grid:
            for cell in row:
                self.assertIs(type(cell), int)
                self.assertIn(cell, (0, 1, 2))

                counts[cell] += 1

        self.assertEqual(counts, [43187, 15376, 1])

    def test_mat_rectangular_orientation_and_string_path(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "rectangular.mat"

            original = np.array(
                [[0, 1, 2], [1, 0, 0]],
                dtype=np.uint8,
            )

            savemat(path, {"map": original})

            self.assertEqual(
                load_maze(str(path)),
                [[0, 1, 2], [1, 0, 0]],
            )

    def test_mat_missing_variable(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "missing_key.mat"

            savemat(path, {"maze": np.array([[2, 0]])})

            with self.assertRaisesRegex(
                ValueError, "variable 'map'"
            ):
                load_maze(path)

    def test_mat_invalid_data(self):
        invalid = (
            np.array([[2, 0.5]]),
            np.array([[2.0, 0.0]]),
            np.array([[2, 2]]),
            np.array([[2, 3]]),
            np.array([[0, 1]]),
            np.empty((0, 2), dtype=int),
            np.array([[[2]]]),
            np.array([[2 + 1j, 0]]),
            np.array([[True, False]]),
        )

        with TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.mat"

            for grid in invalid:
                with self.subTest(grid=grid):
                    savemat(path, {"map": grid})

                    with self.assertRaisesRegex(
                        ValueError, "Invalid MAT map"
                    ):
                        load_maze(path)

    def test_mat_missing_file(self):
        with TemporaryDirectory() as directory:
            with self.assertRaises(OSError):
                load_maze(
                    Path(directory) / "absent.mat"
                )
