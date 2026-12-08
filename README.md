# SBES252 — Wavefront Path Planner

**Cairo University — Faculty of Engineering**

Algorithms in Medicine | Project 01 | December 2026

## Project overview

A complete Python implementation of the Wavefront Path Planning algorithm for two-dimensional environments containing obstacles.

The planner uses eight-direction connectivity, a from-scratch FIFO queue, Breadth-First Search (BFS), and greedy trajectory extraction to generate a complete shortest-distance value map and an optimal trajectory from a specified starting position to the goal.

## Project status

All four members' implementations have been integrated into the main branch.

- All 127 automated tests passed.
- Both official environments were successfully verified.
- Independent value-map and trajectory validation passed.
- Synthetic benchmarks include environments containing up to one million cells.
- All required visualization and experimental outputs are included.
- Clean-clone acceptance testing was completed successfully.

## Features

- Implicit grid graph representation.
- Eight-direction, unit-cost movement.
- Input and coordinate validation.
- From-scratch, fixed-capacity FIFO queue.
- Complete goal-rooted BFS wavefront propagation.
- Deterministic optimal trajectory extraction.
- Independent correctness validators.
- Original input preservation.
- Protection against fixed-width integer overflow.
- Reproducible synthetic environment generation.
- Environment, value-map and trajectory visualization.
- Median runtime benchmarking and CSV export.

## Public interface

```python
from planner import planner

value_map, trajectory = planner(
    map,
    start_row,
    start_column,
)
```

The input environment must be a nonempty rectangular matrix containing integer cell codes:

| Value | Meaning |
|---|---|
| 0 | Free cell |
| 1 | Obstacle |
| 2 | Unique goal |

The public interface uses one-based starting and trajectory coordinates. Internal algorithms use zero-based coordinates.

The returned value map preserves obstacles and the goal, assigns zero to unreachable free cells, and labels each reachable cell with its shortest distance to the goal plus two.

All movements, including diagonal movements, have unit cost. Diagonal corner crossing is allowed under the agreed movement model.

An unreachable start returns an empty trajectory. A start equal to the goal returns a single coordinate representing zero moves.

### Usage example

```python
from planner import planner

grid = [
    [0, 0, 2],
    [0, 1, 0],
    [0, 0, 0],
]

value_map, trajectory = planner(grid, 3, 1)

print(value_map)
print(trajectory)
```

Expected output:

```text
[[4, 3, 2], [4, 1, 3], [5, 4, 4]]
[[3, 1], [2, 1], [1, 2], [1, 3]]
```

## Repository structure

```text
SBES252-Wavefront-Path-Planner/
├── grid.py
├── data_loader.py
├── planner.py
├── queue_structure.py
├── wavefront.py
├── trajectory.py
├── path_validation.py
├── value_map_validation.py
├── visualization.py
├── test_environments.py
├── benchmark.py
├── main.py
├── requirements.txt
├── data/
├── tests/
├── results/
└── docs/
```

## Team contributions

| Member | Responsibilities | Contribution notes |
|---|---|---|
| Member 1 | Grid representation, validation, loaders and public planner integration | [Documentation](docs/member-1.md) |
| Member 2 | FIFO queue and BFS wavefront propagation | [Documentation](docs/member-2.md) |
| Member 3 | Trajectory extraction, independent validators and integration tests | [Documentation](docs/member-3.md) |
| Member 4 | Visualization, synthetic environments, benchmarking and demonstrations | [Documentation](docs/member-4.md) |

Project coordinator: [@AliIbrahim174](https://github.com/AliIbrahim174).

Contribution documentation records the implementation, design decisions, testing, debugging and AI assistance.

## Installation

Python 3.11 or later is required.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Alternatively, on Linux or macOS:

```bash
source .venv/bin/activate
```

Install the supporting dependencies:

```bash
python -m pip install -r requirements.txt
```

NumPy supports numeric input handling and visualization. SciPy is used for MATLAB file loading, and Matplotlib is used for visualization.

The FIFO queue, BFS algorithm and trajectory extraction are implemented from scratch without external pathfinding algorithms.

## Run the project

Execute both official environments:

```bash
python main.py
```

The demonstration loads the environments, executes the planner, validates the results, checks reference expectations and saves the figures.

For headless execution on Windows PowerShell:

```powershell
$env:MPLBACKEND = "Agg"
python main.py
```

## Official environment results

| Metric | Small environment | Large maze |
|---|---:|---:|
| Dimensions | 14 x 20 | 242 x 242 |
| Total cells | 280 | 58564 |
| Public start | (13, 2) | (45, 4) |
| Public goal | (3, 18) | (5, 150) |
| Start value | 21 | 2235 |
| Optimal moves | 19 | 2233 |
| Trajectory coordinates | 20 | 2234 |
| Maximum wavefront label | 21 | 2286 |
| Unreachable free cells | 0 | 0 |
| Value-map validation | Passed | Passed |
| Trajectory validation | Passed | Passed |

### Small environment trajectory

![Small environment trajectory](results/small_trajectory.png)

### Large maze trajectory

![Large maze trajectory](results/big_maze_trajectory.png)

## Algorithm complexity

Let R be the number of rows, C the number of columns, and N = R*C.

Each traversable cell has at most eight neighboring cells.

BFS processes each reachable cell once, with constant-time FIFO queue operations.

| Operation | Time complexity | Space complexity |
|---|---|---|
| Grid validation and copying | O(N) | O(N) |
| FIFO queue operations | O(1) per operation | O(N) allocated |
| Wavefront propagation | O(N) | O(N) |
| Trajectory extraction | O(L+1) | O(L+1) returned path |
| Independent value-map validation | O(N) | O(1) auxiliary |
| Complete planner | O(N) | O(N) |

L represents the number of moves in the optimal trajectory.

The overall theoretical time and space complexity of the public planner are O(RC).

## Experimental evaluation

The benchmark methodology uses one unmeasured warm-up execution followed by three measured planner executions. The reported runtime is the median of the three measurements.

Environment generation, file loading, independent validation, plotting and reporting are excluded from the timed intervals.

### Recorded benchmark results

| Environment | Total cells | Median runtime (seconds) |
|---|---:|---:|
| Synthetic 20 x 20 | 400 | 0.001025 |
| Synthetic 50 x 50 | 2500 | 0.006977 |
| Synthetic 100 x 100 | 10000 | 0.027817 |
| Synthetic 200 x 200 | 40000 | 0.115348 |
| Official 242 x 242 maze | 58564 | 0.167421 |
| Synthetic 500 x 500 | 250000 | 0.771249 |
| Synthetic 1000 x 1000 | 1000000 | 5.299617 |

![Runtime comparison](results/runtime_comparison.png)

The measurements demonstrate empirical scaling behavior. They do not establish exact linear runtime growth.

Peak memory was not measured.

### Reproduce the complete benchmark

```bash
python -c "from main import run_benchmarks; run_benchmarks(sizes=(20,50,100,200,500,1000), obstacle_ratio=0.20, seed=42)"
```

Reproduced execution times may differ depending on hardware, operating-system scheduling and software versions.

Running the demonstrations and benchmarks regenerates files in the results directory. Use a separate repository copy if the original recorded results need to be preserved.

## Testing

Run the complete test suite:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

| Test category | Passed |
|---|---:|
| Coordinator contracts | 4 |
| Grid utilities | 15 |
| Environment loaders | 8 |
| FIFO queue | 4 |
| Wavefront BFS | 8 |
| Trajectory and path validation | 21 |
| Value-map validation | 9 |
| Public planner | 18 |
| Benchmark and environment generation | 20 |
| Visualization | 20 |
| **Total** | **127** |

Failures: 0.

Python compilation also passed.

[Verified post-merge CI execution](https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner/actions/runs/48051329919).

## Generated results

All required generated outputs are located in the results directory:

- [Small environment](results/small_environment.png)
- [Small value map](results/small_value_map.png)
- [Small trajectory](results/small_trajectory.png)
- [Large maze environment](results/big_maze_environment.png)
- [Large maze value map](results/big_maze_value_map.png)
- [Large maze trajectory](results/big_maze_trajectory.png)
- [Runtime comparison](results/runtime_comparison.png)
- [Benchmark measurements](results/benchmark_results.csv)

## Project documentation

- [Official assignment](docs/SBES%20252%20-%20Project%201.pdf)
- [Project implementation guide](docs/PROJECT_GUIDE.md)
- [Data fixtures](data/README.md)
- [Contributor instructions](AGENTS.md)

The final academic report and demonstration video accompany the coursework submission.

This repository is maintained privately for academic coursework.