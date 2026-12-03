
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
| `planner.py` | Public planner integration | Pending |
| `docs/member-1.md` | Contribution documentation | In progress |

Planner integration depends on Member 2's wavefront
propagation and Member 3's trajectory extraction.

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

Coordinate conversion will occur exclusively in
`planner.py` during final integration.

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

### 2.9. Planned planner integration

The public planner function will coordinate the
completed modules without duplicating their algorithms.

Planned pseudocode:

    PLANNER(map, start_row, start_column):
        Validate map

        Validate public integer coordinate types

        Convert public start to zero-based coordinates

        Validate internal start

        goal = FIND_GOAL(map)

        value_map = GENERATE_VALUE_MAP(map, goal)

        internal_path = EXTRACT_TRAJECTORY(
            value_map, start, goal
        )

        Convert internal path to one-based lists

        RETURN value_map, public_path

The planner must return the complete value map,
including when the starting cell is unreachable
or already at the goal.

This section describes planned integration.
The planner remains unimplemented until the required
Member 2 and Member 3 algorithms are merged.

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

The planned BFS traversal has complexity O(V + E),
which is bounded by O(RC) for this grid graph.

Trajectory extraction is expected to require O(L)
time and O(L + 1) returned space.

Including initialization and copying, the future
integrated planner is expected to require:

    Time:  O(RC)
    Space: O(RC)

These are theoretical complexity bounds, not
experimental runtime measurements.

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

### Remaining limitations

The integrated planner is not yet implemented.

The current implementation depends on the following
future algorithms:

- Member 2: generate_value_map(grid, goal)
- Member 3: extract_trajectory(value_map, start, goal)

Full planner correctness, optimal trajectories,
and integrated runtime measurements remain pending.

Any instructor-specific clarification about accepted
libraries or output containers must be coordinated
before changing the agreed interfaces.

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

The final integrated demonstration will be completed
after Members 2 and 3 provide their algorithms.
