# Member 4 — Visualization and Experimental Evaluation

## 1. Responsibilities and files

Assigned branch: `feature/visualization-benchmark`.

Member 4 is responsible for visualizing the environment, wavefront value map and optimal trajectory, generating reproducible synthetic environments, evaluating planner performance and demonstrating the integrated project.

| File | Responsibility | Status |
|---|---|---|
| `visualization.py` | Environment, value-map and trajectory visualization | Complete |
| `test_environments.py` | Reproducible synthetic environments | Complete |
| `benchmark.py` | Planner runtime measurements | Complete |
| `main.py` | Integrated demonstrations and experiments | Complete |
| `tests/test_visualization.py` | Visualization unit tests | Complete |
| `tests/test_benchmark.py` | Benchmark and generator tests | Complete |
| `results/` | Seven figures and benchmark CSV | Complete |
| `docs/member-4.md` | Contribution documentation | Complete |

The implementation reuses the completed production modules of Members 1, 2 and 3 without duplicating or modifying their pathfinding algorithms.

## 2. Design and pseudocode

### 2.1. Visualization

The three visualization functions return Matplotlib Figure objects:

- `plot_environment(grid, start, goal)`
- `plot_value_map(value_map)`
- `plot_trajectory(grid, trajectory)`

Plotting uses internal zero-based coordinates.

The horizontal axis represents columns and the vertical axis represents rows.

The image origin is explicitly set to upper, and equal axis aspect ratio preserves square grid cells.

Environment colors distinguish free cells, obstacles and the goal. The starting point is shown using a blue circular marker, the goal using a yellow star, and the optimal trajectory using a red line.

Pseudocode:

    PLOT_ENVIRONMENT(grid, start, goal):
        Convert grid to an array for visualization
        Create a figure with bounded dimensions
        Display the environment using categorical colors
        Configure equal aspect ratio and upper origin
        Mark start and goal using (column, row)
        Return figure

### 2.2. Wavefront value map

The value-map visualization uses distinct colors for the special labels:

- 0: Unreachable free cell.
- 1: Obstacle.
- 2: Goal.
- Values greater than or equal to 3: Shortest distance plus two.

Reachable cells are displayed using a sequential Viridis color gradient.

For environments containing at most 400 cells, non-obstacle cells are annotated with their wavefront labels. Annotation color is selected using the brightness of the cell background.

Large environments omit individual cell annotations to improve readability and reduce rendering overhead.

A colorbar communicates the wavefront value scale.

### 2.3. Trajectory visualization

Pseudocode:

    PLOT_TRAJECTORY(grid, trajectory):
        Draw the original environment

        IF trajectory is empty:
            Display a no-path message
        ELSE:
            Extract row and column coordinates
            Plot columns horizontally and rows vertically
            Mark the first and last coordinates
            Report len(trajectory) - 1 moves

        Return figure

A singleton trajectory represents a valid zero-move solution.

The plotting functions neither display blocking windows nor save files automatically.

The demonstration module is responsible for saving and closing the figures.

### 2.4. Bounded figure dimensions

The original visualization implementation scaled figure dimensions directly with the environment dimensions.

This could produce an 84.7-inch square figure for the 242 x 242 maze.

The corrected implementation bounds the figure dimensions:

    width = min(12, max(6, columns * 0.35))
    height = min(12, max(5, rows * 0.35))

The maximum figure dimension is therefore 12 inches.

The correction reduces rendering resource requirements without changing the represented environment, wavefront labels or path.

### 2.5. Synthetic environment generation

The function `generate_test_environment(rows, cols, obstacle_ratio, seed)` returns a grid and distinct internal start and goal coordinates.

The outer boundary always consists of obstacles.

Rows and columns must be at least three, with at least two interior cells.

The obstacle ratio must be finite and between zero and one.

A local seeded random generator ensures reproducibility without modifying global random state.

Pseudocode:

    GENERATE_TEST_ENVIRONMENT(rows, cols, ratio, seed):
        Validate dimensions and obstacle probability
        Create a local seeded random generator
        Create a grid initially filled with obstacles
        Collect all interior coordinates
        Select two distinct interior endpoints

        FOR each interior cell:
            Set the cell to free

        FOR each interior cell excluding the endpoints:
            With probability ratio:
                Set the cell to obstacle

        Mark the unique goal with value 2
        Return grid, start, goal

The start remains a free cell with value zero.

The returned grid is directly compatible with the public planner.

Disconnected environments are permitted because detecting unreachable starts is part of the planner's required functionality.

The obstacle ratio is an independent placement probability for eligible interior cells, not an exact obstacle-count guarantee.

### 2.6. Planner benchmarking

The function `benchmark_planner(grid, start_row, start_column)` uses the public planner's one-based starting coordinates.

One warm-up execution is performed before three measured executions.

Pseudocode:

    BENCHMARK_PLANNER(grid, public_start):
        Execute one unmeasured warm-up

        durations = empty list

        REPEAT three times:
            start_time = perf_counter()
            value_map, trajectory = planner(grid, public_start)
            elapsed = perf_counter() - start_time
            Append elapsed to durations

        Calculate median runtime
        Count reachable cells, including the goal
        Determine trajectory length in moves
        Return benchmark metrics

The timed interval contains the planner execution. Environment generation, file loading, independent validation, plotting, printing and CSV writing are excluded.

The median of three measurements reduces sensitivity to an unusually slow or fast individual execution.

The benchmark returns the following fields:

- `rows`
- `cols`
- `cells`
- `reachable_cells`
- `path_moves`
- `runtime_seconds`
- `runs_seconds`
- `peak_memory_bytes`

An unreachable trajectory has path_moves equal to None.

A singleton trajectory has zero moves.

Peak memory is not measured. The peak_memory_bytes field is therefore None, avoiding memory-instrumentation overhead during runtime measurement.

### 2.7. Integrated demonstrations

The main module provides:

- `run_small_example()`
- `run_big_maze()`
- `run_benchmarks()`

Paths are resolved relative to the module location.

Each official demonstration loads the environment and invokes the public planner using the required one-based starting position.

The returned trajectory is converted once to zero-based coordinates for independent validation and visualization.

Both the value map and trajectory are validated before saving figures.

Reference expectations are used for correctness checks, not as substitutes for actual planner outputs.

Pseudocode:

    RUN_DEMONSTRATION:
        Load original environment
        Find goal
        Execute public planner
        Convert public path to internal coordinates
        Validate value map
        Validate trajectory
        Check official reference expectations
        Print calculated results
        Generate environment figure
        Generate value-map figure
        Generate trajectory figure
        Save and close figures

The main module is import-safe.

Benchmark execution is optional through the command-line flag `--benchmarks`, or through an explicit call to `run_benchmarks()`.

## 3. Course references

The contribution applies concepts from:

- Lecture 2: Algorithm analysis and Big-O notation.
- Lecture 7: Graph representation and traversal.
- Tutorial 7: Queue-based graph traversal.
- Lecture 3 and Tutorial 3: Greedy optimal trajectory selection.

Visualization illustrates the wavefront and greedy trajectory algorithms implemented by the other members.

Experimental evaluation compares the observed runtime of the integrated planner with its theoretical complexity.

## 4. Correctness and complexity

Let:

- R be the number of rows.
- C be the number of columns.
- N = R*C be the total number of grid cells.
- V be the number of traversable cells.
- E be the number of traversable undirected edges.
- L be the number of trajectory moves.
- M be the maximum wavefront label.

Each traversable grid vertex has at most eight neighbors.

Therefore, E is bounded by 4V, and V is bounded by N.

The public planner has O(N) time and space complexity.

Synthetic environment generation requires O(N) time and O(N) space because it constructs the grid and collects interior coordinates.

Environment visualization requires O(N) data preparation.

Value-map visualization requires O(N+M) data and color-map preparation. For a valid wavefront map, M is bounded by N+1.

Trajectory visualization requires O(N+L+1) data preparation.

Rendering time additionally depends on the output resolution and graphical elements.

| Operation | Time | Space |
|---|---|---|
| Figure-size calculation | O(1) | O(1) |
| Synthetic environment generation | O(N) | O(N) |
| Environment visualization preparation | O(N) | O(N) |
| Value-map visualization preparation | O(N+M) | O(N+M) |
| Trajectory visualization preparation | O(N+L+1) | O(N+L+1) |
| Planner benchmark | O(N) | O(N) |

The benchmark executes the planner a constant number of times, so repeated measurement does not change its asymptotic complexity.

The benchmarking function does not independently verify shortest-path correctness during the timed intervals. Correctness is established through the separate unit tests, integration tests and independent validators.

## 5. Testing commands, counts and actual results

Testing uses Python unittest and the non-interactive Matplotlib Agg backend.

Commands:

    python -m unittest discover -s tests -p "test_visualization.py" -v

    python -m unittest discover -s tests -p "test_benchmark.py" -v

    python -m unittest discover -s tests -p "test_*.py" -v

    python -m compileall -q grid.py data_loader.py planner.py queue_structure.py wavefront.py trajectory.py path_validation.py value_map_validation.py visualization.py benchmark.py test_environments.py main.py tests

### Verified GitHub CI results

On 8 December 2026, the GitHub Actions workflow for commit `f91d71a47f94a10a0dca31c5a1c41c322bbf88f9` successfully executed the complete repository test suite.

| Test suite | Passed | Failed |
|---|---:|---:|
| Coordinator contract tests | 4 | 0 |
| Grid utilities | 15 | 0 |
| Environment loaders | 8 | 0 |
| FIFO queue | 4 | 0 |
| Wavefront BFS | 8 | 0 |
| Trajectory and path validation | 21 | 0 |
| Value-map validation | 9 | 0 |
| Public planner | 18 | 0 |
| Benchmark and environment generation | 20 | 0 |
| Visualization | 20 | 0 |
| Total | 127 | 0 |

No tests were skipped.

The complete test execution took 1.598 seconds in GitHub Actions.

Python compilation passed.

CI evidence:

https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner/actions/runs/48049432613

The test-suite execution time is not a planner performance benchmark.

### Visualization coverage

Tests verify:

- Figure objects and data dimensions.
- Equal aspect ratio and upper image origin.
- Correct start, goal and trajectory coordinates.
- Small-map annotations.
- Suppression of large-map annotations.
- Labeled colorbar.
- Empty and singleton trajectories.
- Invalid array and coordinate shapes.
- Bounded large figure dimensions.
- Input immutability.

### Benchmark and generator coverage

Tests verify:

- Benchmark dictionary fields.
- Actual planner integration.
- Three measured executions and one warm-up.
- Median runtime calculation.
- Nonnegative runtime measurements.
- Unreachable and zero-move trajectories.
- Narrow corridors and diagonal corner crossing.
- Input immutability.
- Closed environment boundaries.
- Seeded reproducibility.
- Valid distinct interior endpoints.
- Obstacle probabilities of zero and one.
- Invalid dimensions and obstacle probabilities.
- Preservation of global random state.
- Direct planner compatibility and independent validation.
- Minimum valid rectangular environments.

## 6. Official environment results

| Property | Small example | Large maze |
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

These results agree with the project reference cases and the successful permanent public planner integration tests.

The generated trajectory figures report the correct move counts for both environments.

## 7. Experimental methodology

Six synthetic square environments and the original large maze were included.

Synthetic sizes:

- 20 x 20
- 50 x 50
- 100 x 100
- 200 x 200
- 500 x 500
- 1000 x 1000

Experimental configuration:

- Seed: 42.
- Interior obstacle placement probability: 0.20.
- One unmeasured warm-up per environment.
- Three measured executions per environment.
- Runtime statistic: median.
- Runtime measurement: time.perf_counter().
- Peak memory measurement: not performed.

Execution command:

    python -c "from main import run_benchmarks; run_benchmarks(sizes=(20, 50, 100, 200, 500, 1000), obstacle_ratio=0.20, seed=42)"

The complete experiment contains seven environments, seven warm-up executions and 21 measured executions.

All six suggested synthetic sizes were included.

### Benchmark execution environment

- CPU: 11th Gen Intel(R) Core(TM) i7-11800H @ 2.30 GHz.
- System-reported physical memory: 23.77 GiB.
- Operating system: Windows 11, build 26300 (Windows-11-10.0.26300-SP0).
- Python version: 3.13.3.
- NumPy version: 2.3.2.
- SciPy version: 1.18.1.
- Matplotlib version: 3.11.1.

The execution environment specifications were obtained using Python version commands, platform information and Windows CIM system queries.

The recorded benchmark durations describe performance on this execution environment and should not be interpreted as hardware-independent execution times.

## 8. Actual experimental results

The following measurements are recorded in `results/benchmark_results.csv`, committed on 8 December 2026.

| Environment | Total cells | Obstacle density | Reachable cells | Path moves | Median runtime (s) |
|---|---:|---:|---:|---:|---:|
| Synthetic 20 x 20 | 400 | 38.0000% | 248 | 9 | 0.0010253 |
| Synthetic 50 x 50 | 2500 | 25.5600% | 1861 | 18 | 0.0069772 |
| Synthetic 100 x 100 | 10000 | 23.1200% | 7688 | 43 | 0.0278171 |
| Synthetic 200 x 200 | 40000 | 21.6025% | 31358 | 113 | 0.1153481 |
| Official 242 x 242 maze | 58564 | 26.2550% | 43188 | 2233 | 0.1674207 |
| Synthetic 500 x 500 | 250000 | 20.7204% | 198198 | 278 | 0.7712486 |
| Synthetic 1000 x 1000 | 1000000 | 20.2843% | 797149 | 555 | 5.2996171 |

### Individual runtime measurements

All durations are in seconds.

| Environment | Run 1 | Run 2 | Run 3 |
|---|---:|---:|---:|
| 20 x 20 | 0.0010342 | 0.0010253 | 0.0010083 |
| 50 x 50 | 0.0068280 | 0.0069772 | 0.0083586 |
| 100 x 100 | 0.0277160 | 0.0281132 | 0.0278171 |
| 200 x 200 | 0.1162028 | 0.1153481 | 0.1135759 |
| Official maze | 0.1688953 | 0.1667054 | 0.1674207 |
| 500 x 500 | 0.7712486 | 0.7735404 | 0.7689792 |
| 1000 x 1000 | 5.3578760 | 5.2996171 | 4.7300022 |

The committed CSV retains the median measurement, individual durations, dimensions, actual obstacle density, reachable fraction and trajectory length.

### Reachability

The reached fraction is calculated relative to traversable cells, including the goal.

The 20 x 20, 50 x 50 and 100 x 100 synthetic environments and the official maze had no unreachable free cells.

The 200 x 200 and 500 x 500 synthetic environments each had one unreachable free cell.

The 1000 x 1000 synthetic environment had eight unreachable free cells.

All benchmark starting positions were reachable from their corresponding goals.

## 9. Discussion of performance

The measurements show increasing runtime as the total number of cells increases.

Between the 100 x 100 and 200 x 200 environments, the number of cells increases by a factor of four, while the median runtime increases by approximately 4.15.

Between the 500 x 500 and 1000 x 1000 environments, the number of cells again increases by a factor of four, while runtime increases by approximately 6.87.

The smaller experiments broadly follow the expected linear growth.

The larger runtime increase may be influenced by memory allocation, cache behavior, operating-system scheduling and interpreter overhead. These effects were not measured separately.

The theoretical planner complexity remains O(RC), based on complete grid processing, bounded-degree graph traversal and linear-size storage.

The observed measurements do not establish exact linear scaling for every environment.

Obstacle density also influences the amount of reachable graph traversal. The actual obstacle density is higher for smaller synthetic maps because the blocked outer boundary occupies a greater fraction of the environment.

Trajectory length and total grid size are different quantities. The planner generates the complete reachable value map even if the selected trajectory is short.

The official maze has a significantly longer trajectory than the synthetic environments, but its measured runtime is consistent with its much smaller total grid size compared with the largest synthetic maps.

## 10. Generated outputs

All eight required files are committed under `results/`.

| File | Purpose |
|---|---|
| `small_environment.png` | Original small environment and endpoints |
| `small_value_map.png` | Annotated small wavefront map |
| `small_trajectory.png` | Small optimal trajectory of 19 moves |
| `big_maze_environment.png` | Original large maze and endpoints |
| `big_maze_value_map.png` | Large wavefront map |
| `big_maze_trajectory.png` | Large optimal trajectory of 2233 moves |
| `runtime_comparison.png` | Measured median runtime versus total grid cells |
| `benchmark_results.csv` | Actual experimental measurements |

The seven figures were retrieved from GitHub and visually inspected during coordinator review.

The runtime plot uses logarithmic axes to represent the wide range of grid sizes and measured durations.

## 11. Challenges, debugging and limitations

### Branch synchronization

The original Member 4 feature branch contained outdated starter implementations of the shared modules.

After synchronizing the branch with main, all completed planner and loader dependencies became available.

### Floating-point comparison

A benchmark unit test initially failed because it compared elapsed floating-point durations using exact equality.

For example, subtracting 10.0 from 10.3 can produce a floating-point value slightly different from 0.3.

The test was corrected to use numerical tolerance while preserving full-precision benchmark measurements.

### Goal marking

The initial synthetic generator returned the goal separately without marking the corresponding grid cell.

Goal marking was moved into the generator, and regression tests now verify that its returned grid can be passed directly to the public planner.

### Rendering resource requirements

The initial figure dimensions increased without an upper bound.

The corrected implementation limits figure dimensions to 12 inches, reducing rendering overhead for the large maze.

### Coordinate conventions

The public planner uses one-based coordinates, while visualization and validators use zero-based coordinates.

The main demonstration functions perform the necessary conversions before validation and plotting.

### Experimental limitations

The experiments use one seed and one interior obstacle placement probability.

The measured runtimes depend on the execution environment and may vary across repeated executions.

Memory consumption was not measured.

The experiment therefore evaluates runtime behavior rather than providing a complete memory-performance study.

The comparison is not intended to prove exact empirical linear scaling.

## 12. AI assistance and contribution disclosure

Member 4 implemented the original visualization functions, synthetic environment generation, benchmark workflow, integrated demonstrations and associated tests.

The project coordinator subsequently assisted with:

- Benchmark floating-point regression correction.
- Planner-compatible synthetic goal marking.
- Additional integration tests.
- Bounded visualization dimensions.
- Visualization regression tests.
- Generation and verification of the required result files.
- Final contribution documentation.

ChatGPT assisted the coordinator with technical review, corrective implementation guidance, verification and documentation.



## 13. Video demonstration notes

The Member 4 demonstration should cover:

1. Environment and trajectory visualization.
2. The distinction between public and plotting coordinates.
3. Wavefront labels and color mapping.
4. Both official environment demonstrations.
5. Synthetic environment reproducibility.
6. Benchmark timing methodology.
7. Three measured executions and median calculation.
8. The actual runtime comparison figure.
9. Theoretical O(RC) complexity and empirical limitations.
10. Final test results and generated deliverables.