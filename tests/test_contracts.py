"""Coordinator-owned starter checks, not algorithm correctness tests."""
import importlib
import inspect
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ContractTests(unittest.TestCase):
    def test_public_and_internal_signatures(self):
        signatures = {
            'grid': {'validate_map': 'grid', 'validate_start': 'grid start',
                     'find_goal': 'grid', 'get_neighbors': 'row col rows cols',
                     'copy_map': 'grid'},
            'data_loader': {'load_example_map': '', 'load_maze': 'file_path'},
            'planner': {'planner': 'map start_row start_column'},
            'wavefront': {'generate_value_map': 'grid goal'},
            'trajectory': {'extract_trajectory': 'value_map start goal',
                           'select_next_cell': 'value_map current_cell'},
            'path_validation': {'validate_trajectory': 'grid value_map trajectory start goal',
                                'calculate_path_length': 'trajectory'},
            'value_map_validation': {'validate_value_map': 'grid value_map'},
            'visualization': {'plot_environment': 'grid start goal',
                              'plot_value_map': 'value_map', 'plot_trajectory': 'grid trajectory'},
            'test_environments': {'generate_test_environment': 'rows cols obstacle_ratio seed'},
            'benchmark': {'benchmark_planner': 'grid start_row start_column'},
            'main': {'run_small_example': '', 'run_big_maze': ''},
        }
        for module, functions in signatures.items():
            imported = importlib.import_module(module)
            for name, expected in functions.items():
                with self.subTest(module=module, function=name):
                    self.assertEqual(list(inspect.signature(getattr(imported, name)).parameters), expected.split())
        from queue_structure import Queue
        for name, expected in {'__init__': 'self capacity', 'enqueue': 'self item', 'dequeue': 'self',
                               'is_empty': 'self', 'size': 'self'}.items():
            self.assertEqual(list(inspect.signature(getattr(Queue, name)).parameters), expected.split())

    def test_direction_order(self):
        from grid import DIRECTIONS
        self.assertEqual(tuple(DIRECTIONS), ((-1, 0), (0, 1), (1, 0), (0, -1),
                                             (-1, 1), (1, 1), (1, -1), (-1, -1)))

    def test_small_reference_fixture(self):
        for filename in ('example_map.txt', 'expected_small_value_map.txt'):
            grid = [[int(cell) for cell in line.split()] for line in (ROOT / 'data' / filename).read_text().splitlines()]
            self.assertEqual(len(grid), 14)
            self.assertTrue(all(len(row) == 20 for row in grid))
            self.assertEqual(grid[2][17], 2)
            self.assertEqual(sum(row.count(2) for row in grid), 1)
            self.assertEqual(grid[12][1], 0 if filename == 'example_map.txt' else 21)

    def test_original_maze_fixture(self):
        from scipy.io import loadmat
        import numpy as np
        maze = loadmat(ROOT / 'data' / 'maze.mat')['map']
        self.assertEqual(maze.shape, (242, 242))
        self.assertEqual(maze.dtype, np.uint8)
        self.assertEqual(int(maze[4, 149]), 2)
        self.assertEqual(int(maze[44, 3]), 0)
        values, counts = np.unique(maze, return_counts=True)
        self.assertEqual(values.tolist(), [0, 1, 2])
        self.assertEqual(counts.tolist(), [43187, 15376, 1])
