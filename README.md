
<h1 align="center">Wavefront Path Planner</h1>

<p align="center">
  Optimal grid-based path planning using breadth-first search
  and greedy trajectory extraction.
</p>

<p align="center">
  <strong>Cairo University — Faculty of Engineering</strong>
  <br>
  SBES252 · Algorithms in Medicine · Project 01 · December 2026
</p>

<p align="center">
  <a href="https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner/actions/workflows/python-checks.yml">
    <img src="https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner/actions/workflows/python-checks.yml/badge.svg?branch=main" alt="Python checks">
  </a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Tests-127%20passed-2EA44F" alt="127 tests passed">
  <img src="https://img.shields.io/badge/Complexity-O(RC)-555555" alt="Complexity">
</p>

<p align="center">
  <a href="#overview">Overview</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#public-interface">Usage</a> ·
  <a href="#official-results">Results</a> ·
  <a href="#benchmarking">Benchmarks</a> ·
  <a href="#testing">Testing</a> ·
  <a href="#contributors">Contributors</a>
</p>

---

## Overview

Wavefront Path Planner is a Python implementation of optimal path
planning in finite two-dimensional grid environments containing
obstacles.

The planner constructs a complete shortest-distance value map using
goal-rooted Breadth-First Search (BFS), then extracts an optimal
trajectory through deterministic greedy descent.

The core algorithms and FIFO queue are implemented from scratch,
without external pathfinding implementations.

| 19 moves | 2,233 moves | 1,000,000 cells | 127 tests |
|:---:|:---:|:---:|:---:|
| Small optimal path | Large maze optimal path | Largest benchmark | Automated verification |

### Result preview

<table>
  <tr>
    <th>Official small environment</th>
    <th>Official large maze</th>
  </tr>
  <tr>
    <td width="50%">
      <img src="results/small_trajectory.png" alt="Small environment optimal trajectory" width="100%">
    </td>
    <td width="50%">
      <img src="results/big_maze_trajectory.png" alt="Large maze optimal trajectory" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center">14 × 20 grid · 19 moves</td>
    <td align="center">242 × 242 grid · 2,233 moves</td>
  </tr>
</table>

## Features

- Implicit grid graph representation.
- Eight-direction connectivity with unit-cost movements.
- Strict map and starting-coordinate validation.
- From-scratch fixed-capacity FIFO queue.
- Complete goal-rooted BFS wavefront propagation.
- Deterministic optimal trajectory extraction.
- Independent distance-map and trajectory verification.
- Original environment preservation.
- Protection against fixed-width integer overflow.
- Reproducible synthetic environment generation.
- Non-blocking Matplotlib visualization.
- Median runtime benchmarking and CSV export.

## Architecture

The public planner separates environment representation, wavefront
propagation and trajectory extraction into independent modules.

```mermaid
flowchart TD
    A["Environment and public start coordinates"]
    B["planner.py"]
    C["grid.py: validation and goal lookup"]
    D["Convert start to zero-based coordinates"]
    E["wavefront.py: BFS propagation"]
    F["queue_structure.py: FIFO queue"]
    G["Complete value map"]
    H["trajectory.py: greedy extraction"]
    I["Convert trajectory to one-based coordinates"]
    J["Return value_map and trajectory"]
    K["Independent validators"]
    L["visualization.py"]
    M["Generated result figures"]

    A --> B
    B --> C
    C --> D
    D --> E
    E <--> F
    E --> G
    G --> H
    H --> I
    I --> J
    G --> J
    J --> K
    K --> L
    L --> M
```

Independent validation and visualization are performed by the
demonstration workflow outside the public planner.

### Algorithm

1. Validate the environment and starting coordinates.
2. Locate the unique goal.
3. Initialize the wavefront with the goal label of 2.
4. Propagate shortest-distance labels using a FIFO queue.
5. Continue until the entire reachable region has been processed.
6. Extract a trajectory by selecting neighboring cells whose labels
   decrease by exactly one.
7. Return the complete value map and optimal trajectory.

For a reachable cell `c`, its wavefront label satisfies:

```text
value(c) = shortest_distance(c, goal) + 2
```

Consequently:

```text
optimal_path_moves = start_value - 2
```

## Quick Start

### Requirements

- Python 3.11 or later
- NumPy
- SciPy
- Matplotlib

The automated CI workflow tests Python 3.11 and 3.13.

### Clone the repository

Clone the public repository to explore, execute and evaluate the project locally.

```bash
git clone https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner.git
cd SBES252-Wavefront-Path-Planner
```

### Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Run the official demonstrations

```bash
python main.py
```

This executes the small example and the large maze, validates the
computed outputs, checks the reference results and saves the generated
figures.

For headless execution on Windows PowerShell:

```powershell
$env:MPLBACKEND = "Agg"
python main.py
```

## Public Interface

```python
from planner import planner

value_map, trajectory = planner(
    map,
    start_row,
    start_column,
)
```

### Input specification

The environment must be a nonempty rectangular matrix containing
integer cell codes.

| Cell value | Meaning |
|:---:|---|
| `0` | Free cell |
| `1` | Obstacle |
| `2` | Unique goal |

Public starting coordinates are **one-based**.

The internal algorithms use **zero-based** coordinates.

All eight movement directions have equal unit cost, including diagonal
movements. Diagonal corner crossing is permitted.

Invalid input maps or starting coordinates raise `ValueError`.

### Output specification

The planner returns two values:

- `value_map`: an independent nested list of Python integers
  containing the complete wavefront labels.
- `trajectory`: a list of one-based coordinate pairs representing
  an optimal path, including its start and goal.

| Output label | Meaning |
|:---:|---|
| `0` | Unreachable free cell |
| `1` | Obstacle |
| `2` | Goal |
| `v >= 3` | Reachable cell, `v - 2` moves from the goal |

An unreachable start returns an empty trajectory. A start equal to
the goal returns a single coordinate representing zero moves.

The public planner does not modify the original environment, print,
plot or read files.

### Example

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

## Repository Structure

```text
SBES252-Wavefront-Path-Planner/
├── .github/
│   └── workflows/
│       └── python-checks.yml
├── data/
├── docs/
├── results/
├── tests/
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
├── AGENTS.md
└── README.md
```

### Module responsibilities

| Module | Responsibility |
|---|---|
| `grid.py` | Grid validation, neighbors and coordinate utilities |
| `data_loader.py` | Text and MATLAB environment loading |
| `planner.py` | Public API and algorithm integration |
| `queue_structure.py` | From-scratch FIFO queue |
| `wavefront.py` | Complete BFS distance propagation |
| `trajectory.py` | Deterministic greedy trajectory extraction |
| `path_validation.py` | Independent path verification |
| `value_map_validation.py` | Independent distance-label verification |
| `visualization.py` | Environment and trajectory figures |
| `test_environments.py` | Seeded synthetic environment generation |
| `benchmark.py` | Planner execution-time measurements |
| `main.py` | Integrated demonstrations and benchmark experiments |

## Official Results

Both instructor-supplied environments were successfully evaluated.

| Metric | Small environment | Large maze |
|---|---:|---:|
| Dimensions | 14 × 20 | 242 × 242 |
| Total cells | 280 | 58,564 |
| Public start | (13, 2) | (45, 4) |
| Public goal | (3, 18) | (5, 150) |
| Start value | 21 | 2235 |
| Optimal moves | 19 | 2233 |
| Trajectory coordinates | 20 | 2234 |
| Maximum wavefront label | 21 | 2286 |
| Unreachable free cells | 0 | 0 |
| Value-map validation | Passed | Passed |
| Trajectory validation | Passed | Passed |

### Wavefront value maps

<table>
  <tr>
    <th>Small environment</th>
    <th>Large maze</th>
  </tr>
  <tr>
    <td width="50%">
      <img src="results/small_value_map.png" alt="Small environment wavefront value map" width="100%">
    </td>
    <td width="50%">
      <img src="results/big_maze_value_map.png" alt="Large maze wavefront value map" width="100%">
    </td>
  </tr>
</table>

The small environment matches the supplied reference value map
exactly. Both environments pass independent correctness validation.

## Correctness

The FIFO BFS processes cells in nondecreasing order of distance
from the goal.

Each newly discovered cell is marked before being enqueued,
ensuring that every reachable cell enters the queue at most once.

Trajectory extraction follows neighbors whose wavefront labels
decrease by exactly one. Since each valid movement has unit cost,
this produces a shortest path.

The independent value-map validator checks the following invariants:

- Every reached non-goal cell has a neighbor labeled one less.
- Adjacent reached cells differ in value by at most one.
- A reached cell cannot be adjacent to an unreachable free cell.
- The original obstacles, goal, dimensions and valid cell types
  are preserved.

Together, these conditions verify the shortest-distance labels
without executing a second BFS.

## Complexity Analysis

Let:

- `R` be the number of rows.
- `C` be the number of columns.
- `N = R × C` be the total number of cells.
- `L` be the number of moves in the optimal trajectory.

Every traversable cell has at most eight neighbors.

| Operation | Time | Space |
|---|---|---|
| Neighbor enumeration | O(1) | O(1) |
| Map validation | O(N) | O(1) auxiliary |
| Independent map copying | O(N) | O(N) |
| FIFO enqueue or dequeue | O(1) | O(N) allocated queue |
| Complete wavefront generation | O(N) | O(N) |
| Trajectory extraction | O(L+1) | O(L+1) returned path |
| Trajectory validation | O(L+1) | O(1) auxiliary |
| Value-map validation | O(N) | O(1) auxiliary |
| **Complete planner** | **O(N)** | **O(N)** |

Therefore, the complete planner has theoretical time and space
complexity of **O(RC)**.

## Benchmarking

### Methodology

Each benchmark uses:

1. One unmeasured warm-up execution.
2. Three measured planner executions.
3. The median of the measured runtimes.

Timing includes the public planner's input validation,
wavefront generation and trajectory extraction.

Environment generation, file loading, independent validation,
visualization and reporting are excluded from the timed intervals.

### Recorded experimental results

| Environment | Total cells | Obstacle density | Optimal moves | Median time (s) |
|---|---:|---:|---:|---:|
| Synthetic 20 × 20 | 400 | 38.00% | 9 | 0.001025 |
| Synthetic 50 × 50 | 2,500 | 25.56% | 18 | 0.006977 |
| Synthetic 100 × 100 | 10,000 | 23.12% | 43 | 0.027817 |
| Synthetic 200 × 200 | 40,000 | 21.60% | 113 | 0.115348 |
| Official 242 × 242 maze | 58,564 | 26.26% | 2233 | 0.167421 |
| Synthetic 500 × 500 | 250,000 | 20.72% | 278 | 0.771249 |
| Synthetic 1000 × 1000 | 1,000,000 | 20.28% | 555 | 5.299617 |

<p align="center">
  <img src="results/runtime_comparison.png" alt="Measured planner runtime versus grid size" width="85%">
</p>

The experiments illustrate empirical scaling behavior across
different environment sizes. They do not establish exact linear
runtime growth.

Peak process memory was not measured.

### Experimental configuration

| Component | Configuration |
|---|---|
| Processor | Intel Core i7-11800H |
| Physical memory | 23.77 GiB |
| Operating system | Windows 11 |
| Python | 3.13.3 |
| NumPy | 2.3.2 |
| SciPy | 1.18.1 |
| Matplotlib | 3.11.1 |
| Random seed | 42 |
| Interior obstacle probability | 0.20 |
| Measured runs per environment | 3 |

### Reproduce the experiments

Run the standard demonstrations and default benchmarks:

```bash
python main.py --benchmarks
```

Run the complete six-size synthetic benchmark and the official maze:

```bash
python -c "from main import run_benchmarks; run_benchmarks(sizes=(20,50,100,200,500,1000), obstacle_ratio=0.20, seed=42)"
```

Reproduced execution times may differ depending on hardware,
software versions and operating-system scheduling.

> [!NOTE]
> Running demonstrations and benchmarks regenerates files in `results/`.
> Use a separate repository copy to preserve the original recorded
> experimental outputs.

## Testing

Execute the complete automated test suite:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

### Test coverage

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

### Continuous integration

The GitHub Actions workflow verifies:

- Python 3.11 and Python 3.13 compatibility.
- Dependency installation.
- Python compilation.
- All unit and integration tests.
- Both official environment demonstrations.
- Independent correctness validation.
- Reference result checks.
- Generation of the six official environment figures.

The full suite and both demonstrations passed on both Python
versions in the verified polishing-branch CI execution.

[View verified CI results](https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner/actions/runs/48105992354)

## Generated Outputs

| Environment | Environment figure | Value map | Trajectory |
|---|---|---|---|
| Small example | [PNG](results/small_environment.png) | [PNG](results/small_value_map.png) | [PNG](results/small_trajectory.png) |
| Large maze | [PNG](results/big_maze_environment.png) | [PNG](results/big_maze_value_map.png) | [PNG](results/big_maze_trajectory.png) |

Additional experimental outputs:

- [Benchmark measurements — CSV](results/benchmark_results.csv)
- [Runtime comparison — PNG](results/runtime_comparison.png)

## Contributors

Developed collaboratively as part of SBES252 — Algorithms in Medicine.

| Contributor | Responsibility | Documentation |
|---|---|---|
| [@AliIbrahim174](https://github.com/AliIbrahim174) | Member 1 — Grid, loaders, planner integration and coordination | [Contribution](docs/member-1.md) |
| [@Ahmedattay](https://github.com/Ahmedattay) | Member 2 — FIFO queue and wavefront BFS | [Contribution](docs/member-2.md) |
| [@Nabolya](https://github.com/Nabolya) | Member 3 — Trajectory, validators and integration tests | [Contribution](docs/member-3.md) |
| [@rreemmkk0044](https://github.com/rreemmkk0044) | Member 4 — Visualization, synthetic environments and benchmarking | [Contribution](docs/member-4.md) |

The individual contribution documents record implementation
responsibilities, design decisions, testing, debugging and
AI-assistance disclosures.


## Documentation

For detailed technical explanations, contribution records and
development references, visit the
[Project Documentation Index](docs/README.md).

| Document | Description |
|---|---|
| [Documentation index](docs/README.md) | Central navigation for all project documentation |
| [Official assignment](docs/SBES%20252%20-%20Project%201.pdf) | Original coursework requirements |
| [Project implementation guide](docs/PROJECT_GUIDE.md) | Engineering contracts and development plan |
| [Data documentation](data/README.md) | Official input files and reference fixtures |
| [Contributor instructions](AGENTS.md) | Development workflow and ownership guidelines |

The individual contribution records are available in the
[Contributors](#contributors) section.


## Academic Context

This project was developed for the Algorithms in Medicine course
at Cairo University, Faculty of Engineering.

The final technical report and demonstration video accompany
the academic submission.

This repository is publicly available as an academic portfolio project, documenting the implementation, correctness verification and experimental evaluation of the Wavefront Path Planning algorithm.

---

<p align="center">
  <strong>Wavefront Path Planner</strong>
  <br>
  SBES252 · Cairo University · 2026
</p>
