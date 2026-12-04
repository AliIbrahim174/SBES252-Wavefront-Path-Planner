
# Member 1 — Grid Graph and Planner Integration

## 1. Responsibilities and files

Member 1 is responsible for representing the environment
as an implicit grid graph, validating inputs, enumerating
neighbors, loading the supplied environments, and integrating
the public planner interface.

Assigned branch: `feature/grid-planner`.


| File | Responsibility | Status |
|---|---|---|
| `grid.py` | Grid representation and utilities | Complete |
| `data_loader.py` | Environment loading | Complete |
| `tests/test_grid.py` | Grid unit tests | Complete |
| `tests/test_data_loader.py` | Loader unit tests | Complete |
| `planner.py` | Public planner integration | Complete |
| `docs/member-1.md` | Contribution documentation | Complete |

Planner integration uses Member 2's wavefront
propagation and Member 3's trajectory extraction.

Both dependencies have been implemented, tested,
reviewed and merged into main.

The public planner is implemented on the
feature/grid-planner branch and is ready for
its final integration pull request.


## 2. Design and pseudocode

### 2.1. Implicit grid graph

The environment is represented as a rectangular matrix
with R rows and C columns.

The allowed cell codes are:

- 0: Free cell.
- 1: Obstacle.
- 2: Goal.

Each traversable cell represents a graph vertex.
Two traversable cells are connected when they are
horizontally, vertically, or diagonally adjacent.

The graph is undirected and unweighted.
All valid movements have a unit cost.

Instead of constructing an explicit adjacency matrix
or adjacency list, neighboring coordinates are generated
on demand.

This representation avoids unnecessary edge storage.

### 2.2. Coordinate conventions

Internal coordinates are zero-based tuples:

    (row, column)

The public planner interface uses one-based coordinates:

    planner(map, start_row, start_column)

The public trajectory is a list of two-element lists:

    [[row, column], ...]

Public-to-internal coordinate conversion occurs
in `planner.py` before start validation.

After trajectory extraction, both coordinates
are incremented by one and returned as lists.

The value map is returned without transposition
or coordinate conversion.

Member 4 converts public coordinates back to
internal coordinates when invoking validators
and visualization functions.

Matrix rows increase downward, and columns increase
toward the right.

### 2.3. Movement priority

The shared immutable DIRECTIONS tuple defines the
following order:

| Priority | Direction | Offset |
|---|---|---|
| 1 | Up | (-1, 0) |
| 2 | Right | (0, 1) |
| 3 | Down | (1, 0) |
| 4 | Left | (0, -1) |
| 5 | Upper right | (-1, 1) |
| 6 | Lower right | (1, 1) |
| 7 | Lower left | (1, -1) |
| 8 | Upper left | (-1, -1) |

Diagonal corner crossing is allowed under the agreed
movement contract.

Orthogonal and diagonal moves have the same cost.

The direction order provides deterministic tie-breaking
when selecting among equally optimal descending neighbors.

### 2.4. Map validation and goal lookup

The private `_scan_map()` helper validates the original
map and locates its unique goal.

Pseudocode:

    SCAN_MAP(grid):
        Require a nonempty two-dimensional sequence
        Determine the number of columns
        goal = None

        FOR each row:
            Require the correct number of columns

            FOR each cell in the row:
                Require an integer cell code
                Require the code to be 0, 1, or 2

                IF cell equals 2:
                    IF goal already exists:
                        Raise ValueError

                    goal = (row, column)

        IF goal does not exist:
            Raise ValueError

        RETURN goal

`validate_map()` calls this helper and returns None
when validation succeeds.

`find_goal()` calls the same helper and returns
the zero-based goal coordinates.

Sharing the helper avoids duplicated validation logic.

Python and NumPy integer scalars are accepted.
Booleans, floating-point values, invalid cell codes,
ragged matrices, and empty matrices are rejected.

### 2.5. Start validation

`validate_start()` assumes the map has already
been validated.

Pseudocode:

    VALIDATE_START(grid, start):
        Require two integer coordinates

        IF coordinates are outside the grid:
            Raise ValueError

        IF starting cell is an obstacle:
            Raise ValueError

        RETURN None

The boundary check occurs before matrix indexing
because Python supports negative indices.

Starting at the goal is valid.

### 2.6. Neighbor enumeration

`get_neighbors()` generates all in-bounds neighboring
coordinates in the agreed direction order.

Pseudocode:

    GET_NEIGHBORS(row, col, rows, cols):
        neighbors = empty list

        FOR each (dr, dc) in DIRECTIONS:
            nr = row + dr
            nc = col + dc

            IF 0 <= nr < rows AND 0 <= nc < cols:
                Append (nr, nc) to neighbors

        RETURN neighbors

The function does not filter obstacles.

Member 2's wavefront algorithm and Member 3's
trajectory algorithm determine whether neighboring
cells are eligible for traversal.

### 2.7. Independent map copying

`copy_map()` constructs a new nested list and converts
every cell into a Python integer.

Pseudocode:

    COPY_MAP(grid):
        copied_grid = empty list

        FOR each row in grid:
            copied_row = empty list

            FOR each cell in row:
                Append int(cell) to copied_row

            Append copied_row to copied_grid

        RETURN copied_grid

The original map and copied map do not share writable
rows.

Python integers also avoid the fixed-width overflow
associated with NumPy uint8 values.

This is important because the expected maximum
wavefront label of the supplied large maze is 2286,
which exceeds the uint8 maximum of 255.

The value 2286 is a reference expectation from the
project guide, not a measured result of this implementation.

### 2.8. Environment loaders

Two environment formats are supported.

#### Small environment

`load_example_map()` reads `data/example_map.txt`.

The path is resolved relative to the module location,
rather than the current working directory.

Each line is split into integer tokens to construct
one matrix row.

The resulting grid is validated and copied before
being returned.

#### Large environment

`load_maze(file_path)` loads a MATLAB file using
`scipy.io.loadmat`.

Only the variable named `map` is requested.

The matrix is validated before integer conversion
to prevent malformed values from being silently
truncated.

The function returns independent nested lists of
Python integers without transposing the matrix.

Both loaders follow the same processing sequence:

    Read environment
    Validate structure and cell codes
    Convert to independent Python integer grid
    Return grid

SciPy is used for MAT-file I/O only.
No external pathfinding algorithm is used.


### 2.9. Public planner integration

The public planner connects the completed modules
without duplicating their algorithms.

Its agreed signature is:

    planner(map, start_row, start_column)

The return value is a tuple containing:

- A complete value map as nested Python integer lists.
- An optimal trajectory as one-based coordinate lists.

Pseudocode:

    PLANNER(map, start_row, start_column):

        VALIDATE_MAP(map)

        Require integer public coordinates

        start = (
            int(start_row) - 1,
            int(start_column) - 1
        )

        VALIDATE_START(map, start)

        goal = FIND_GOAL(map)

        value_map = GENERATE_VALUE_MAP(map, goal)

        internal_path = EXTRACT_TRAJECTORY(
            value_map, start, goal
        )

        public_path = empty list

        FOR each (row, col) in internal_path:
            Append [row + 1, col + 1] to public_path

        RETURN value_map, public_path

The planner reuses Member 1's _is_integer() helper
to reject invalid coordinate types before conversion.

Coordinates are converted to Python integers
before subtracting one to prevent unsigned
NumPy integer underflow.

Member 2's BFS algorithm produces the entire
value map independently of the starting cell.

Member 3's trajectory extraction selects the first
optimal descending neighbor in the shared
eight-direction priority order.

The planner handles unreachable starts by returning
an empty trajectory.

When the start equals the goal, the trajectory
contains exactly one coordinate.

In both cases, the complete value map is returned.

No file reading, printing, plotting, benchmarking
or independent output validation occurs inside
the public planner function.

This separation keeps the public interface
import-safe and suitable for automated grading.


## 3. Course references

The contribution uses concepts from:

- Lecture 7: Graph representation and graph traversal.
- Lecture 2: Algorithm analysis and Big-O notation.
- Tutorial 7: Queue-based traversal context for the
  shared grid interface.
- Lecture 3 and Tutorial 3: Greedy choices and optimal
  descending-neighbor selection used by the planner.

BFS propagation and trajectory extraction are separate
team responsibilities and are not implemented in the
Member 1 grid utilities.

## 4. Correctness and complexity

### 4.1. Correctness

Map validation ensures that the environment has valid
dimensions, valid cell codes, and exactly one goal.

Start validation ensures that the starting position
is inside the grid and is not an obstacle.

Neighbor enumeration is correct because all eight
possible movement offsets are examined exactly once.
Only coordinates satisfying the row and column bounds
are included.

The returned neighbor order preserves the shared
movement priority.

Map copying produces independent writable rows and
normalizes cells to Python integers.

Both loaders validate their input before returning
the agreed grid representation.


### Integrated planner correctness

Input validation guarantees a valid rectangular
environment with exactly one goal and a valid
traversable starting position.

The public coordinate conversion preserves the
identity of the selected starting cell.

Member 2's BFS assigns each reachable cell its
shortest distance from the goal plus two.

Member 3's trajectory extraction repeatedly selects
an adjacent cell whose value is exactly one smaller.

Consequently, a reachable starting cell with value v
produces a trajectory containing exactly v - 2 moves.

The final coordinate conversion preserves the path
while returning the required public one-based format.

The complete value map is generated even when the
start is unreachable or already at the goal.

No modification of the original environment occurs.

### 4.2. Complexity analysis

Let:

- R = number of rows.
- C = number of columns.
- N = R * C.
- V = number of traversable vertices.
- E = number of valid undirected edges.
- L = number of moves in the returned trajectory.

| Function | Time | Auxiliary space | Returned space |
|---|---|---|---|
| `validate_map()` | O(RC) | O(1) | O(1) |
| `find_goal()` | O(RC) | O(1) | O(1) |
| `validate_start()` | O(1) | O(1) | O(1) |
| `get_neighbors()` | O(1) | O(1) | O(1) |
| `copy_map()` | O(RC) | O(1) | O(RC) |
| `load_example_map()` | O(RC)* | O(RC)* | O(RC) |
| `load_maze()` | O(RC)* | O(RC)* | O(RC) |
| `planner()` | O(RC) | O(RC) | O(RC) |

*For processing valid decoded maps. File-reading and
decoding costs also depend on the encoded file size.

Map validation and copying require linear traversal
of the matrix.

Neighbor enumeration is O(1) because the number of
candidate directions is fixed at eight, independently
of the environment dimensions.

The grid graph has a maximum degree of eight.

Therefore:

    E <= 4V
    V <= R * C


The implemented BFS traversal has complexity
O(V + E), which is bounded by O(RC) for this
grid graph.

Trajectory extraction requires O(L + 1) time
and O(L + 1) returned space.

The final public coordinate conversion also
requires O(L + 1) time and returned space.

The integrated planner performs the following:

| Operation | Time complexity |
|---|---|
| Map validation | O(RC) |
| Coordinate type validation | O(1) |
| Coordinate conversion | O(1) |
| Start validation | O(1) |
| Goal lookup | O(RC) |
| Wavefront propagation | O(RC) |
| Trajectory extraction | O(L + 1) |
| Public path conversion | O(L + 1) |

For a reachable start:

    L + 1 <= V <= R * C

A shortest path does not repeat vertices.

Therefore, the overall complexity is:

    Time:  O(RC)
    Space: O(RC)

The space complexity includes the value map,
fixed-capacity queue, internal path and
public trajectory.

These are theoretical complexity bounds,
not measured runtime or memory benchmarks.

Experimental performance evaluation belongs
to Member 4.


## 5. Testing commands, counts and actual results

Tests are implemented using Python's unittest library.

Commands:

    python -m unittest discover -s tests -p "test_grid.py" -v

    python -m unittest discover -s tests -p "test_data_loader.py" -v

    python -m compileall -q grid.py data_loader.py tests

### Verified results

The four committed implementation and test files
were retrieved from GitHub and reconstructed in an
isolated AI-assisted execution environment.

Their Git blob hashes matched the committed files.
Both original environment fixture hashes also matched.

Execution environment:

- Python 3.13.5
- NumPy 2.3.5
- SciPy 1.17.0

| Test suite | Executed | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| Grid utilities | 15 | 15 | 0 | 0 |
| Data loaders | 8 | 8 | 0 | 0 |
| Total | 23 | 23 | 0 | 0 |

Python compilation also succeeded.

The tests cover:

- Valid rectangular and open-boundary maps.
- Empty, ragged, and malformed maps.
- Invalid cell codes and coordinate types.
- Missing and multiple goals.
- Obstacle and out-of-bounds starts.
- NumPy integer compatibility.
- Center, edge, and corner neighbors.
- Exact movement priority.
- Independent map copying.
- Prevention of fixed-width integer overflow.
- Correct fixture dimensions and goal locations.
- Working-directory-independent loading.
- Missing MAT variables and files.
- Invalid MAT data and matrix orientation.

### Loaded environment verification

| Property | Small example | Large maze |
|---|---|---|
| Dimensions | 14 x 20 | 242 x 242 |
| Total cells | 280 | 58564 |
| Internal goal | (2, 17) | (4, 149) |
| Public goal | (3, 18) | (5, 150) |
| Public start | (13, 2) | (45, 4) |
| Output cell type | Python int | Python int |

The large maze contains 43187 free cells,
15376 obstacles, and one goal.

These results verify environment loading only.
They do not establish shortest-path correctness
or integrated planner performance.


### Final planner implementation verification

The planner was implemented after Member 2's
and Member 3's algorithms were merged into main.

Before planner integration, the merged main branch
passed all 69 discovered repository tests in
GitHub Actions.

Post-merge CI evidence:

https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner/actions/runs/47359356150

The committed planner and its production
dependencies were subsequently reconstructed
in an isolated AI-assisted Python environment.

Git blob hashes were verified against the
repository, including the original small map,
expected small value map and MATLAB maze.

Execution environment:

- Python 3.13.5
- NumPy 2.3.5
- SciPy 1.17.0

The independent verification executed 12 temporary
planner tests without modifying the repository's
committed test files.

| Verification | Result |
|---|---|
| Public function signature | Pass |
| Small official environment | Pass |
| Large official environment | Pass |
| Diagonal corner crossing | Pass |
| Deterministic tie-breaking | Pass |
| Start equals goal | Pass |
| Unreachable start | Pass |
| NumPy integer compatibility and overflow prevention | Pass |
| Invalid coordinate rejection | Pass |
| Invalid map rejection | Pass |
| Input immutability | Pass |
| Singleton environment | Pass |

Total: 12 executed, 12 passed, 0 failed.

Test suite execution time: 0.297 seconds.

Python compilation also passed.

The reported execution time includes verification
and assertions; it is not a planner benchmark.

### Actual public planner results

| Metric | Small environment | Large maze |
|---|---|---|
| Dimensions | 14 x 20 | 242 x 242 |
| Public start | (13, 2) | (45, 4) |
| Public goal | (3, 18) | (5, 150) |
| Start value | 21 | 2235 |
| Optimal moves | 19 | 2233 |
| Trajectory coordinates | 20 | 2234 |
| Maximum label | 21 | 2286 |
| Unreachable free cells | 0 | 0 |
| Distance invariants | Pass | Pass |
| Input immutability | Pass | Pass |
| Deterministic output | Pass | Pass |

The complete small value map matches the
supplied reference fixture exactly.

These results were observed by executing the
committed public planner on the supplied
environment data.

The temporary verification tests do not replace
Member 3's permanent end-to-end planner tests.

The final repository-wide integration test gate
and Member 4's experimental benchmarks remain
separate project tasks.


## 6. Challenges, debugging and limitations

### Coordinate indexing

Python uses zero-based indexing, while the assignment
uses one-based public coordinates.

The implementation keeps internal coordinates
zero-based. Public coordinate conversion will be
performed only at the planner boundary.

### Boolean and integer validation

Python treats bool as a subclass of int.
NumPy also provides separate integer scalar types.

Explicit type validation accepts valid integer
scalars while rejecting booleans and non-integer
cell codes.

### Boundary handling

Negative indices are valid in Python sequences.

Explicit boundary checks prevent movement or start
coordinates from incorrectly accessing the opposite
side of the grid.

### Map mutation

A shallow copy of the outer list would share its
inner rows with the original map.

Independent row construction prevents unintended
modification of the input environment.

### Integer overflow

The original large maze uses uint8 values.

Converting validated cells to Python integers
avoids overflow when wavefront labels exceed 255.

### File paths and matrix orientation

The small fixture path is resolved relative to the
loader module.

MATLAB matrix orientation is preserved without
manual transposition.


### Dependency integration

The planner initially remained unimplemented
because wavefront propagation and trajectory
extraction belonged to other team members.

After both dependencies were merged, the planner
was implemented using their agreed interfaces.

No other member's production algorithm was
duplicated inside planner.py.

### Public coordinate normalization

Public coordinates are checked for valid
integer types before conversion.

NumPy integer scalars are converted to Python
integers before subtracting one.

This prevents unsigned integer underflow and
rejects fractional coordinates, booleans and
NumPy duration values.

### Python environment setup

The local verification initially encountered
a missing SciPy dependency while importing
data_loader.py.

The required packages are declared in
requirements.txt and can be installed using:

    python -m pip install -r requirements.txt

This was an environment setup issue rather
than a pathfinding algorithm defect.

### Remaining limitations

All Member 1 production functions are implemented.

The planner depends on:

- Member 2: generate_value_map(grid, goal)
- Member 3: extract_trajectory(value_map, start, goal)

Both dependencies are implemented and integrated.

The independent public planner checks passed
on both supplied environments.

Permanent end-to-end planner tests remain
Member 3's responsibility.

Visualization, runtime benchmarking and final
experimental results remain Member 4's
responsibility.

Any instructor-specific clarification regarding
allowed libraries, standalone submission files
or output containers must be coordinated
before changing the agreed public interface.


## 7. AI assistance / disclosure

ChatGPT assisted with implementation suggestions,
unit-test design, code explanations, documentation,
and independent review of the committed source.

The member is responsible for reviewing and
understanding the implementation and verifying
the results before submission.

Any additional disclosure required by the instructor
must be included in the final project submission.

## 8. Video demonstration notes

Suggested demonstration sequence:

1. Explain the environment matrix and cell codes.
2. Explain the implicit graph representation.
3. Demonstrate the eight-direction movement order.
4. Show neighbor enumeration at an edge or corner.
5. Explain map and start validation.
6. Explain independent copying and integer overflow.
7. Demonstrate loading both supplied environments.
8. Show the unit-test results.
9. Explain the time and space complexity.
10. Demonstrate the public planner after integration.

The public planner is now implemented and can
be demonstrated on both official environments.

The final video should include the public
function call, coordinate conversion, complete
value map, optimal trajectory and the actual
verification results.

Member 4's visualization and benchmark results
will support the final integrated demonstration.