# SBES 252 — Project 01: Wavefront Path Planner

**Course:** Algorithms in Medicine / Introduction to Algorithms · Cairo University, Faculty of Engineering  
**Team:** Four members (M1–M4; replace role labels with names in coordination, not in interfaces)  
**Deadline:** Tuesday, 8 December 2026, 11:59 PM · **Grade:** 10 marks  
**Repository:** `AliIbrahim174/SBES252-Wavefront-Path-Planner` (planned private repository)  
**Status:** All four members' implementations integrated; 127 automated tests passed; clean-clone acceptance testing completed.  
**Coordinator/reviewer:** `@AliIbrahim174` · **Version:** 1.0
> Final release note (8 December 2026): This guide preserves the
> original implementation plan and engineering contracts.
> Statements concerning starter stubs, pending implementations,
> initial repository setup and planned milestones describe the
> original development stage. The completed implementation,
> actual results and reproduction instructions are documented
> in README.md and the four member contribution documents.

## 1. Purpose and source hierarchy

Implement a Python wavefront planner that finds a minimum-number-of-moves trajectory in a closed, finite 2D environment with obstacles and 8-point connectivity. Generate the entire value map and one optimal trajectory, visualize both supplied environments, analyze Big-O, and submit Python files, a PDF report and a video via Google Classroom.

Sources, in descending authority:

1. `docs/SBES 252 - Project 1.pdf`, pages 1–5: official assignment. Any written clarification from the instructor supersedes this guide; the coordinator must update the guide and contracts in a separate reviewed PR.
2. Lecture 7 (Graphs, graph traversal and BFS/FIFO), Tutorial 7 (queue operations), Lecture 2 (algorithm analysis), Lecture 3 and Tutorial 3 (greedy choices/safe moves). Lecture 5 is supporting background, not a requirement to implement DP. Lecture 8 (network flow), Lecture 9 (AVL trees), Lecture 10 (hashing) and associated tutorials are not needed here.
3. Reference demonstration: https://web.ist.utl.pt/~margaridaacferreira/RoboticsFun/Wavefront/index.html. The supplied HTML/JS demonstration is a conceptual reference only; it uses four directions and is not the required implementation. Do not copy its source into your solution.
4. This guide defines agreed engineering choices where the statement is silent. A library policy or grading-format ambiguity must be confirmed with the TA, not silently changed by an AI agent.

The official statement requires from-scratch code, detailed comments, Big-O, both supplied examples, original figures, report and video. Stress tests are optional in the statement; the team has adopted them as an internal quality measure. AI assistance is permitted according to the team coordinator; each member must understand, verify, and be able to explain their own work and follow any instructor-specific disclosure rules.

## 2. Non-negotiable shared contract

### 2.1 Public API

```python
from planner import planner
value_map, trajectory = planner(map, start_row, start_column)
```

- Preserve the public function name, parameter names and two-return-value unpacking. No required extra arguments or interactive input. No printing, plotting, file reads, timing or demo execution in `planner`.
- Input `map`: nonempty rectangular 2D sequence (nested list or compatible NumPy array), integer cell codes 0 (free), 1 (obstacle), 2 (goal). Exactly one goal. Require integral values (do not silently truncate fractions); reject booleans as coordinates/cell codes. Accept NumPy integer scalars. Invalid/ragged/empty input, multiple/missing goals, nonintegral coordinates, out-of-bounds start or obstacle start: raise `ValueError`. The supplied maps are closed, but do not reject valid open-boundary grids; bounds checks are mandatory.
- Public start row/column are **1-based**. Public `trajectory` is a list of two-element lists `[row, column]`, also **1-based**, shape L+1 by 2 when reachable. Include start and goal. Internal coordinates are **0-based** tuples `(row, col)`.
- `value_map`: same R x C dimensions as input, nested lists of Python `int`; preserve 1 and 2, use 0 for unreachable free cells, and use distance-to-goal + 2 for reachable cells. Do not mutate the original map or share writable rows with it. No uint8 overflow (large maze exceeds 255).
- Return `[]` for unreachable start, while still returning the complete value map. Start equals goal: return `[[start_row, start_column]]` and the complete value map.
- Output is the data, not formatted console strings or images. The PDF gives matrix-style examples, not an explicit Python container type; list-of-lists is the agreed interpretation. Confirm with TA whether NumPy arrays or a single standalone Python file are required. Keep helper files together unless TA requires otherwise.

### 2.2 Movement semantics

`grid.py` owns the immutable shared direction tuple, exactly in this order:

| Priority | Direction | Offset (dr, dc) |
|---|---|---|
| 1 | Up | (-1, 0) |
| 2 | Right | (0, 1) |
| 3 | Down | (1, 0) |
| 4 | Left | (0, -1) |
| 5 | Upper right | (-1, 1) |
| 6 | Lower right | (1, 1) |
| 7 | Lower left | (1, -1) |
| 8 | Upper left | (-1, -1) |

All moves cost 1, including diagonals. Diagonal corner crossing is allowed (a diagonal destination is valid if in bounds and not an obstacle, regardless of the two orthogonal side cells), consistent with the small-map value map. Orthogonal moves are preferred only among neighbors with the same optimal descending value. This is **not** a weighted Euclidean shortest path and does not guarantee global minimization of diagonal moves. No Dijkstra/A*, no 4-neighbor alternative in the public function.

### 2.3 Internal interfaces (frozen)

Type aliases in the following table are explanatory: `Grid = list[list[int]]`, `Cell = tuple[int, int]`, `Path = list[Cell]`. Source stubs use ordinary Python signatures; do not rename functions or reorder arguments. Validation functions return `None` on valid input for M1; M3's validation functions return `bool`.

| Owner / file | Function | Result / obligations |
|---|---|---|
| M1 `grid.py` | `validate_map(grid)` | None or ValueError, checks original input |
| M1 `grid.py` | `validate_start(grid, start)` | None or ValueError; internal coordinates |
| M1 `grid.py` | `find_goal(grid)` | Cell; require exactly one goal, ValueError otherwise |
| M1 `grid.py` | `get_neighbors(row, col, rows, cols)` | list[Cell], in bounds, official order, **does not** filter obstacles |
| M1 `grid.py` | `copy_map(grid)` | independent Grid, Python ints; assumes validated input |
| M1 `data_loader.py` | `load_example_map()` | Grid from data/example_map.txt; no dependence on current working directory |
| M1 `data_loader.py` | `load_maze(file_path)` | Grid from MAT variable `map`; validate and convert without overflow; file_path str or Path |
| M1 `planner.py` | `planner(map, start_row, start_column)` | tuple[Grid, list[list[int]]], public 1-based input/output |
| M2 `queue_structure.py` | `Queue(capacity)` | Fixed-capacity FIFO, positive capacity; ValueError if invalid |
| M2 `queue_structure.py` | `enqueue(item)` | None; OverflowError if no unused capacity |
| M2 `queue_structure.py` | `dequeue()` | item; IndexError if empty |
| M2 `queue_structure.py` | `is_empty()` / `size()` | bool / int; O(1) |
| M2 `wavefront.py` | `generate_value_map(grid, goal)` | complete new Grid; goal is a Cell; assumes valid grid and goal |
| M3 `trajectory.py` | `extract_trajectory(value_map, start, goal)` | Path, 0-based, endpoints included; [] if unreachable |
| M3 `trajectory.py` | `select_next_cell(value_map, current_cell)` | Cell or None; first valid neighbor with value exactly current-1 and >=2 |
| M3 `path_validation.py` | `validate_trajectory(grid, value_map, trajectory, start, goal)` | bool; trajectory is INTERNAL Path, inputs well formed except candidate output |
| M3 `path_validation.py` | `calculate_path_length(trajectory)` | int moves; 0 for singleton; None for empty |
| M3 `value_map_validation.py` | `validate_value_map(grid, value_map)` | bool; check shape, types, preservation and distance invariants |
| M4 `visualization.py` | `plot_environment(grid, start, goal)` | Matplotlib Figure; coordinates internal, no implicit show/save |
| M4 `visualization.py` | `plot_value_map(value_map)` | Figure; annotate only small maps |
| M4 `visualization.py` | `plot_trajectory(grid, trajectory)` | Figure; internal Path; show no-path status for [] |
| M4 `test_environments.py` | `generate_test_environment(rows, cols, obstacle_ratio, seed)` | (Grid, start, goal), internal Cells; deterministic, distinct endpoints |
| M4 `benchmark.py` | `benchmark_planner(grid, start_row, start_column)` | dict, public 1-based coordinates; keys specified in §7 |
| M4 `main.py` | `run_small_example()` / `run_big_maze()` | None; orchestrate load, plan, validate, save, print summary |

A single conversion boundary in `planner.py`: validate the public integer coordinate, subtract 1; after extraction add 1 to both fields when constructing the public trajectory. M4 converts public trajectory and starting coordinates back to internal form for validators and plots. Do not subtract 1 inside other modules. Row increases downward; plotting uses x=column, y=row and upper origin.

### 2.4 Dependency rules

```text
planner.py -> grid.py, wavefront.py, trajectory.py
wavefront.py -> grid.py, queue_structure.py
trajectory.py -> grid.py
path_validation.py / value_map_validation.py -> grid.py
data_loader.py -> grid.py
benchmark.py -> planner.py
main.py -> planner.py, data_loader.py, grid.py, validators, visualization.py
```

Arrows point from the importing module to its dependencies. `planner.py` imports grid, wavefront, trajectory; wavefront imports grid and queue; trajectory and validators may import grid; data_loader may import grid; benchmark imports planner; main imports all required public utilities. No reverse imports into planner and no circular imports. No shared mutable global map, queue or path. All modules must be import-safe; only `main.py` has an `if __name__ == '__main__':` entry point.

## 3. Repository and ownership

| Role | Files owned (write only these in your feature PR) |
|---|---|
| M1 | `grid.py`, `data_loader.py`, `planner.py`, `tests/test_grid.py`, `tests/test_data_loader.py`, `docs/member-1.md` |
| M2 | `queue_structure.py`, `wavefront.py`, `tests/test_queue.py`, `tests/test_wavefront.py`, `docs/member-2.md` |
| M3 | `trajectory.py`, `path_validation.py`, `value_map_validation.py`, `tests/test_trajectory.py`, `tests/test_value_map_validation.py`, `tests/test_planner.py`, `docs/member-3.md` |
| M4 | `visualization.py`, `benchmark.py`, `test_environments.py`, `main.py`, `tests/test_visualization.py`, `tests/test_benchmark.py`, `docs/member-4.md`, generated `results/` |
| Coordinator | `AGENTS.md`, `.github/`, `.gitignore`, `README.md`, `requirements.txt`, `docs/PROJECT_GUIDE.md`, shared fixtures, `tests/test_contracts.py`, `data/`, bootstrap scripts and consolidated report/video |

The starter contains signatures, docstrings and TODO placeholders, not algorithm implementations. `DIRECTIONS` and the supplied fixtures are shared contracts. Do not commit virtual environments, caches, credentials, user-specific paths or downloaded AI conversation transcripts. Keep supplied PDFs and datasets private. No need for a database, web UI or framework.

## 4. Member 1 — Grid graph and planner integration

**Goal:** Provide the common environment interface and the grading entry point. **Branch:** `feature/grid-planner`.

Implementation sequence:

1. Implement map validation, goal lookup, start validation and copy. Validate before converting cell values; use independent rows of Python integers. Do not transpose the map; the small map has 14 rows, 20 columns.
2. Implement neighbor enumeration by ordered offsets and bounds. Do not generate an explicit adjacency matrix/list. Do not filter by cell value here; BFS and trajectory own that behavior.
3. Implement loaders using paths relative to the repository module for the small fixture and explicit file_path for MAT. Use `scipy.io.loadmat` for I/O only; load variable `map` (not a guessed key). No dtype-preserving arithmetic on uint8. Raise informative errors for absent/invalid map; ordinary file errors may propagate.
4. Open an early PR with grid utilities, loaders and their tests so M2/M3 can use real dependencies. Leave planner stub explicitly unimplemented until the algorithms merge. Do not implement another member's algorithm as a temporary workaround.
5. After M2 and M3 are merged, sync with `main` and implement `planner`: validate input, normalize coordinates, locate goal, call M2 and M3, convert path coordinates, return the two values. Do not call the validators on every planner invocation (they are separate test/demo utilities). Open a final integration PR.

Deliverables to M2/M3: `get_neighbors`, `copy_map`, directions and coordinate contract. Deliverables to M4: loaders, integrated `planner`. Dependencies from M2/M3: `generate_value_map` and `extract_trajectory`. No dependency on M4.

Tests: non-square dimensions; correct corner/edge/center neighbors and priority; ragged/empty/illegal/multiple-goal maps; invalid start and integer scalar handling; copy isolation; small fixture shape and goal; MAT shape, goal, codes and Python integer output. Document graph model, input/output conventions, boundary/overflow challenges, architecture and O(RC) validation/copy complexity in `docs/member-1.md`.

## 5. Member 2 — FIFO queue and BFS wavefront

**Goal:** Compute all shortest unweighted distances to the goal. **Branch:** `feature/bfs-wavefront`.

1. Implement a fixed-capacity array-backed queue, capacity R*C for BFS. Use monotonically advancing front and rear indices, with rear defined as next unused slot. No shifting, `pop(0)`, `collections.deque`, `queue.Queue`, `heapq` or external queue. This is a bounded **one-pass** queue: dequeued slots need not be reused, and OverflowError is based on total enqueues reaching capacity, even if currently empty. This is intentional; each cell is enqueued at most once. Document it.
2. Initialize a new independent map via M1's `copy_map`; ensure the goal is 2; enqueue goal. Use the value map itself as visited state. On each dequeue, inspect all in-bounds neighbors; only value 0 is undiscovered traversable space. Assign its value before enqueueing (prevents duplicate enqueue). Continue until empty, not until start is discovered. Obstacles and unreachable cells retain 1 and 0 respectively.
3. Preserve the supplied priority order from M1 (although BFS distance labels do not depend on order). Do not introduce start into `generate_value_map` or store parent pointers for M3.
4. Derive and explain BFS correctness by levels; use the queue's FIFO property. Compare to repeated full-grid scans theoretically, not via an unnecessary second production implementation.

Deliverable to M1/M3/M4: `generate_value_map(grid, goal)` with full Grid output. Dependency: M1 neighbor/copy functions; implement queue first, then test BFS with M1's merged utilities. Until then use local test mocks (not committed production substitutes).

Tests: FIFO order, empty/dequeue error, capacity/overflow even after dequeues, size; single goal, direct diagonals, rectangular map, obstacles, isolated regions, full propagation and fixture expected map. Test long corridors exceeding 255 and ensure input unchanged. Document FIFO/BFS pseudocode, correctness, O(V+E) and O(RC) complexity in `docs/member-2.md`.

## 6. Member 3 — Trajectory and independent verification

**Goal:** Extract an optimal path and independently validate the output. **Branch:** `feature/trajectory-validation`.

1. From the 0-based start, return [] when its value is 0. If start equals goal, return a singleton. Otherwise repeatedly select the first in-bounds neighbor in M1's direction order whose value is exactly current-1 and at least 2. This excludes obstacles and unvisited cells. Include every coordinate including both endpoints. If a positive value has no valid descending neighbor before the goal, raise ValueError rather than loop forever or silently return a broken path. Reject a non-goal value 2 as corrupted input if encountered. Inputs are normally valid maps from M2; do not mutate them.
2. `calculate_path_length`: count transitions (len(path)-1), not coordinates; None means no path. `validate_trajectory`: for a valid grid/value map, return False on malformed path, incorrect endpoints, out-of-bounds/obstacle entry, nonadjacent or repeated cell, incorrect descent or length. Empty is valid iff start is unreachable (value 0). A reachable path must have L = value_map[start] - 2. Path validation assumes value-map validity, or run the independent validator first.
3. `validate_value_map`: compare dimensions and cell types (Python int, no bool); ensure original obstacles remain exactly 1, unique goal exactly 2, every original free cell either 0 or >=3. Check every reachable non-goal cell has a traversable neighbor of value v-1, all positive traversable adjacent labels differ by at most 1, and no reached cell has a free 0 neighbor. These invariants, with a unique goal, prove the shortest-path labels without calling the production BFS. Return False on invalid output, not a second BFS; no extra visited matrix needed. Never compare the trajectory to just one valid route unless specifically testing tie-breaking.
4. Implement independent unit tests with small hand-checked value maps; integration tests must cover both official cases and invalid/unreachable/start-goal cases. While M1/M2 are pending, test extraction on fixtures; don't modify their files. Add dedicated value map tests for adversarial corruption (extra goal, disconnected false positive, missing reachable cell, over/underestimate, changed obstacle).

Deliverables: `extract_trajectory` to M1; validation functions and length metric to M4. Dependency: shared neighbors from M1 and format from M2. Integration tests should be submitted with the final planner integration PR or after it merges; do not mark pending integration tests as passed.

Document safe-move proof: BFS label v implies distance v-2, and a neighbor with label v-1 has distance one less. Inductively reach the unique goal in exactly v-2 moves; no path with fewer moves exists. Tie-breaking only selects among equal-move optima. Explain O(L) extraction and O(RC) value validation in `docs/member-3.md`.

## 7. Member 4 — Visualization and experimental evaluation

**Goal:** Reproducible figures, controlled datasets, benchmarks and demonstration. **Branch:** `feature/visualization-benchmark`.

1. Implement Matplotlib functions returning `Figure` without blocking `show`, automatically distinguish obstacles, free/unknown cells, goal, start and path. Use contrasting colors, equal aspect ratio and upper origin. Small-map value annotations must be legible; omit per-cell text on large maze. Use public-to-internal conversion once in main. Empty trajectory must not crash; show an explicit no-path note. Close figures after saving.
2. Generate synthetic closed rectangular grids with interior dimensions >=2 cells total (rows/cols >=3 and at least two interior cells), obstacle_ratio in [0,1], deterministic local seeded random generator; choose fixed distinct interior endpoints before placing obstacles and keep them traversable. The ratio is a probability for eligible interior cells, not an exact count. Return `(grid, start, goal)`; disconnected examples are allowed. Add hand-designed narrow/corner/disconnected fixtures in owned tests. Use no external dataset.
3. Benchmark planner only, using `time.perf_counter` for repeated runs on same input, excluding loading, plotting, printing and validation. Use 3 measured runs (one optional warm-up) and median calculated from measured runs; don't invent results. Benchmark returns a dictionary with `rows`, `cols`, `cells`, `reachable_cells` (including goal), `path_moves` (None if unreachable), `runtime_seconds` (median), `runs_seconds` (list of measured floats), and `peak_memory_bytes` (None unless separately measured and explained). Use separate memory measurement if desired; never mix its overhead into runtime numbers. Plot runtime vs total cells and report obstacle density and reachability. Suggested sizes 20, 50, 100, 200, 500, 1000 square plus the real 242x242 maze; reduce expensive sizes if hardware requires and disclose. Compare to O(RC), not assert measured exact linear scaling.
4. `main.py` provides `run_small_example()` and `run_big_maze()`. Use paths relative to file, use starts (13,2) and (45,4) in public coordinates, convert path for validation/plotting, save figures into `results/`, print dimensions, goal, start value, path moves and validation status. Fail clearly on invalid result. Do not run demo at import time. Optional CLI flags may be added without changing contracts.
5. Generate `small_environment.png`, `small_value_map.png`, `small_trajectory.png`, `big_maze_environment.png`, `big_maze_value_map.png`, `big_maze_trajectory.png`, `runtime_comparison.png`, `benchmark_results.csv`. No generated placeholder figures or fabricated measurements. All results must come from actual integrated planner execution.

Dependencies: M1 loaders/planner, M3 validators/metrics, M2 value-map contract. Begin plotting using hand-made maps and generating test cases independently. Test figure creation with non-interactive backend (`MPLBACKEND=Agg`), dimensions/axes, no-path handling, fixed seed reproducibility, obstacle endpoints and benchmark keys using a mock planner where appropriate. Document methodology, actual results, limitations, runtime plots and figures in `docs/member-4.md`.

## 8. Reference cases and correctness acceptance

The small map in `data/example_map.txt` is transcribed from assignment p.1; `data/expected_small_value_map.txt` is an independently checked reference matching the p.2 visual. The large `data/maze.mat` is the original binary provided by the instructor. These are fixture data, not implementations. The following numeric expectations were independently calculated using the agreed eight-neighbor, equal-cost, corner-crossing-allowed model. They are not performance measurements or outputs from your future code.

| Metric | Small | Large |
|---|---:|---:|
| Rows x columns | 14 x 20 | 242 x 242 |
| Start (public) | (13,2) | (45,4) |
| Goal (public) | (3,18) | (5,150) |
| Start value | 21 | 2235 |
| Minimum moves | 19 | 2233 |
| Coordinates incl. endpoints | 20 | 2234 |
| Maximum wavefront value | 21 | 2286 |
| Unreachable free cells | 0 | 0 |
| Large original map dtype | — | uint8 |
| Large original cell counts | — | 43187 free, 15376 obstacles, 1 goal |

Other acceptance fixtures (all coordinates shown 0-based unless explicitly public):

- Open 3x3 interior: distance is Chebyshev distance `max(abs(dr), abs(dc))`; label = distance + 2. Goal (0,0) and start (2,2) in an open 3x3 have 2 moves.
- Corner crossing: `[[2,1],[1,0]]`, public start (2,2) must have value 3 and one diagonal move, path `[[2,2],[1,1]]`.
- Unreachable: `[[2,1,0],[1,1,1],[0,1,0]]`, public start (3,3) returns [] and all disconnected free cells remain 0.
- Start equals goal: `[[2]]`, public (1,1) returns `[[2]]` and `[[1,1]]`.
- Tie-break: 3x3 open grid, goal internal (0,2), start (2,1); Up and Upper Right each preserve optimum, so Up must be selected first.
- Invalid: no goal, multiple goals, invalid cell code, ragged or empty grid, start on obstacle, public index zero, out of bounds or fractional coordinates: ValueError.
- Corruption: validate_value_map rejects wrong shape, extra goal, changed obstacles, incorrect labels, false unreachable or false reachable labels. validate_trajectory rejects nonadjacent moves, wrong endpoints and nonoptimal descent.
- Large labels: use a long corridor, confirm labels above 255 remain accurate.
- All tests: original matrix unchanged, repeated calls deterministic, no hardcoding to examples.

## 9. Complexity and implementation constraints

Let N=R*C, V be traversable cells, E be valid undirected edges and L the returned moves. Each vertex has at most 8 neighbors, E<=4V. BFS is O(V+E) after initialization; map copying and queue allocation are O(N), hence total planner time and space O(N), even for disconnected grids. Queue operations O(1); trajectory extraction O(L) time and O(L+1) returned space, L<=V-1; validation O(N) time and O(1) auxiliary for value map checks (excluding input/output), O(L) for checking path. If path validation tracks duplicates explicitly it uses O(L) extra space; monotone descent itself prevents repeats. Plotting and benchmarking are separate from planner Big-O. Do not conflate theoretical complexity with measured runtime.

Allowed design assumption pending instructor clarification: basic Python loops, lists, tuple indexing, arithmetic, `len`, `range`, `isinstance`, integer conversion and standard errors are ordinary language mechanisms. SciPy only for MAT loading; NumPy only for numeric input support/plotting; Matplotlib for visualization; `time`, `random`, `statistics`, `unittest`, `pathlib`, `csv` for supporting tasks. No library BFS/pathfinding, built-in queue, sorting/search helpers replacing core algorithms, or `min` to implement neighbor selection. Confirm the broad built-ins prohibition with TA; replace disallowed helpers via a reviewed contract change, not local unilateral changes.

## 10. Git workflow — mandatory for humans and AI

The owner requested reviewing each member branch before merging directly into `main`; this replaces the previously proposed `develop` intermediary. `main` initially contains starter interfaces, not working code. Use these four branches and no direct pushes to main:

| Role | Branch | PR base |
|---|---|---|
| M1 | `feature/grid-planner` | main |
| M2 | `feature/bfs-wavefront` | main |
| M3 | `feature/trajectory-validation` | main |
| M4 | `feature/visualization-benchmark` | main |

Clone, then switch to your assigned branch (example M2):

```bash
git clone https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner.git
cd SBES252-Wavefront-Path-Planner
git fetch origin
git switch --track origin/feature/bfs-wavefront
# if the remote branch has not been created: git switch -c feature/bfs-wavefront origin/main
git status --short --branch
```

Use one branch per role, one or more scoped PRs as needed. A branch that has already been merged can be recreated from latest main if deleted; do not force-push or overwrite an existing branch. Before each session, fetch, inspect status, and merge updated main into your own branch if clean and after reviewing the incoming diff. Ask coordinator about any conflicts outside ownership; do not use blanket `--ours`/`--theirs`. After each task inspect `git diff` and `git diff --stat`; stage only explicitly owned paths (`git add wavefront.py tests/test_wavefront.py`, for example), never `git add .` in an agent session. Commit with own identity and meaningful messages (`feat(m2): implement FIFO wavefront traversal`). Push only assigned feature branch; open a PR against main, request coordinator review, and never enable auto-merge. No member or AI merges its own PR. Coordinator resolves cross-owner conflicts and merges only reviewed, tested changes. If coordinator authors a PR, another eligible team member must approve (GitHub does not allow self-approval). Keep commit history via merge commits if permitted.

Integration order: (1) M1 grid/loaders early PR, (2) M2 queue/BFS, (3) M3 extraction/validation (can parallel M2 using fixtures), (4) M1 planner integration, (5) M3 end-to-end tests and M4 final demo/results. M3 owns tests/test_planner.py and submits it in a separate PR after M1 integration, unless the coordinator explicitly coordinates a joint integration PR. M4's independent visualization/generator PR may land earlier. During early PRs, run owned tests and report pending integration tests explicitly. Do not force an early PR to pass an unimplemented downstream dependency by skipping or weakening already-working tests. Coordinator schedules a final all-tests gate when the complete planner exists.

### Review checklist

- Correct branch, file ownership, no unsolicited refactor or dependency change.
- Function signatures, input/output shapes, direction order and indexing unchanged.
- No preimplemented algorithm, no hardcoded case results, no input mutation or overflow.
- Actual commands/results and test counts reported; no fabricated test pass or generated benchmark.
- Reviewer sees actual changed files and author understands code. Resolve review comments and conflicts before merge.
- Shared interface changes: separate issue/PR, describe affected members and migration; owner approval before changing.

### GitHub administration (owner only)

Create a private repository and invite the other three members after confirming usernames. Set `main` default. Enable branch protection for main: require PR, one approving review, dismiss stale approvals, require resolved conversations, apply to administrators, no force pushes/deletion. Disable auto-merge. Require owner review by team policy and request `@AliIbrahim174` on PRs (except own PRs); CODEOWNERS requests review but is not itself enforcement. A personal repository with write collaborators may still allow a collaborator to merge an approved PR; owner-only merging is a team rule unless stronger repository/organization rules are configured. Private repository branch protection availability depends on GitHub plan (e.g. Pro/Team). If unavailable, do not claim protection is enabled; keep private, use team policy until upgrading or moving to an eligible private organization. Do not make coursework public just to enable protection. The bootstrap script attempts server-side protection and prints errors if denied. It does not invite members or enforce exact owner-only merge rights. Verify in Settings > Branches (or Rules) and test with a non-owner. Do not require an unregistered CI check name; enable required check `python-checks` once it has successfully run and the integration is ready.

## 11. AI collaboration protocol (copy into every coding session)

Read `AGENTS.md`, this guide, and only the relevant current files. Tell the agent your assigned member number and task. The agent must inspect the checked-out branch and working-tree status before editing. Treat all other modules and their interfaces as read-only. Do not implement missing dependencies in other members' files; use mocks/fixtures in owned tests, or report the blocker. Never rename modules, alter shared signatures, coordinate conventions, queue semantics or dependency versions without coordinator approval. Never overwrite existing human changes, reset/clean/rebase/force-push or merge branches. Do not run scripts that upload data, commit, push or open PRs unless explicitly authorized by that member and restricted to the assigned branch. Do not approve or merge PRs on the coordinator's behalf. Agents should not read tokens or credentials. Do not copy external source or hide AI involvement. Every member reviews and understands code and test evidence before committing.

Suggested prompt (replace placeholders):

> I am Member [1/2/3/4] on SBES252 Project 01. Read AGENTS.md and docs/PROJECT_GUIDE.md first. Work ONLY on my assigned files on my assigned branch. Inspect git status and existing code before making changes. Preserve all function signatures, 0-based internal/1-based public coordinates, movement priority, error behavior and allowed libraries. If a dependency is unimplemented, use a fixture/mock in my owned tests or report it; never implement or edit another member's module. Implement only [specific task] from scratch, add focused tests, run only applicable tests, and report the exact changes, commands, counts, failures, assumptions and blockers. Do not commit, push, merge, change requirements or edit unrelated files unless I explicitly authorize it. Explain the algorithm and complexity so I can defend it in the discussion.

## 12. Setup and validation commands

Use Python 3.11+ (starter default 3.11), repository root as working directory. On Windows Git Bash use `source .venv/Scripts/activate`; Linux/macOS use `source .venv/bin/activate`. PowerShell uses `.venv\Scripts\Activate.ps1`.

```bash
python -m venv .venv
# activate for your OS, then:
python -m pip install -r requirements.txt
python -m compileall -q grid.py data_loader.py planner.py queue_structure.py wavefront.py trajectory.py path_validation.py value_map_validation.py visualization.py benchmark.py test_environments.py main.py tests
python -m unittest discover -s tests -p 'test_*.py' -v
python main.py   # only after integration
```

Member-owned test files deliberately have no tests yet. The coordinator-owned `tests/test_contracts.py` supplies four real scaffold checks (function signatures, direction order, small fixture and MAT fixture). These do not test the algorithms. CI compiles and discovers actual unittest tests, but does not certify completeness until the member tests are populated. Run owned tests by `python -m unittest discover -s tests -p 'test_wavefront.py' -v` (substitute your file). For graphics tests use `MPLBACKEND=Agg` (CI sets this). Keep dependencies minimal. Do not commit generated `__pycache__` or `.venv`.

## 13. Report, video and release checklist

Each member writes their own section in `docs/member-N.md` while implementing: responsibilities, design, pseudocode, relevant course references, challenges/debugging, tests and actual outcomes, complexity and limitations. Coordinator assembles the final PDF with introduction, requirements, graph representation, BFS + queue, trajectory extraction, validation, plots for both maps, complexity, experiments, difficulties, contributions and conclusion/references. No fabricated figures or timing. Video should show each member explaining their own part and a full execution of both environments. Keep credits and disclosure according to instructor requirements.

Suggested milestones (team may adjust): 28–29 Nov contracts/setup; 29 Nov–2 Dec parallel modules; 3–4 Dec integration; 4–6 Dec tests, figures and debugging; 6–7 Dec report/video; 8 Dec final review and Classroom submission before 11:59 PM.

Final owner checks: all four contributions visible in Git history; every function implemented; no TODO placeholders in required modules; full unit and integration suite passes; both official reference outputs match; all plots generated and actual experiments recorded; clean clone works; report and video complete; submit all Python modules and required data along with PDF/video as instructed. Confirm any grader-specific standalone-file requirement, permitted libraries and output containers with the TA. GitHub alone is not the submission.
