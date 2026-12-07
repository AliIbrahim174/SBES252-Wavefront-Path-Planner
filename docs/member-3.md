# Member 3 — Trajectory & Algorithm Verification

Branch: `feature/trajectory-validation`

## Responsibilities and files

| File | Content |
|---|---|
| `trajectory.py` | `select_next_cell`, `extract_trajectory` |
| `path_validation.py` | `validate_trajectory`, `calculate_path_length` |
| `value_map_validation.py` | `validate_value_map` |
| `tests/test_trajectory.py` | extraction, path validation and path length tests |
| `tests/test_value_map_validation.py` | valid and deliberately corrupted value maps |
| `tests/test_planner.py` | end-to-end tests of the public planner |

The only dependency used by the three modules is Member 1's `grid.get_neighbors`. Coordinates are internal 0-based `(row, col)`.

## Design and pseudocode

Value map labels: `1` obstacle, `2` goal, `0` unreachable free cell, `v >= 3` a cell `v - 2` moves from the goal.

### Trajectory extraction

```
if value[start] == 0: return []
path = [start]; current = start
while current != goal:
    if value[current] == 2: error (second "goal")
    next = first neighbor, in the official order, with value == value[current] - 1 >= 2
    if no such neighbor: error (broken map)
    append next; current = next
if value[goal] != 2: error
return path
```

Order: Up, Right, Down, Left, Upper right, Lower right, Lower left, Upper left. The order only chooses between equally short routes. All moves cost 1, so it does not minimise the number of diagonal moves.

### Path validation

An empty path is valid only if `value[start] == 0`. Otherwise the path must have exactly `value[start] - 1` cells; each cell must be a pair of integers, in bounds and not an obstacle; each step must reach one of the 8 neighbors and lower the label by exactly 1; the first cell must be the start and the last the goal, labelled 2. It accepts any optimal route, not only the tie-break route. It assumes the value map is correct.

### Value map validation

1. Same shape as the grid, nested lists of Python `int` (no `bool`).
2. Obstacles stay `1`, the goal stays `2`, free cells are `0` or `>= 3`.
3. For every reached cell (`>= 2`): no free neighbor is `0`; reached neighbors differ by at most 1; a non-goal cell has a neighbor labelled `v - 1`.

No BFS is run, so the check is independent of Member 2's code.

## Course references

As listed in the project guide: Lecture 7 and Tutorial 7 (graphs, BFS, FIFO), Lecture 2 (algorithm analysis), Lecture 3 and Tutorial 3 (greedy choices and safe moves).

## Correctness and complexity

Let `d(c)` be the true minimum number of moves from cell `c` to the goal.

**Safe move.** In a correct map a label `v` means `d = v - 2`. A neighbor labelled `v - 1` has distance one less, so moving there is on a shortest path. BFS guarantees such a neighbor exists (the cell that discovered `c`). By induction the goal is reached in exactly `v - 2` moves, and no shorter path exists. The greedy choice therefore never needs backtracking.

**Termination.** The label drops by 1 each step, so no cell repeats. On a corrupted map the function raises `ValueError`.

**Why the value map checks are enough.**
- *A path that short exists:* following the `v - 1` neighbors from a cell labelled `v` reaches label 2, which only the unique goal has. So `d(c) <= v - 2`.
- *Nothing reachable is missed:* no reached cell touches a free `0` cell, so everything connected to the goal is labelled.
- *No label is too large:* along a shortest path from the goal, labels start at 2 and rise by at most 1 per move. So `v <= d(c) + 2`.
- Together `v = d(c) + 2`. A region cut off from the goal cannot be labelled, because it has no chain down to 2.

`N = R*C` cells, `L` moves; each cell has at most 8 neighbors.

| Function | Time | Auxiliary space |
|---|---|---|
| `select_next_cell` | O(1) | O(1) |
| `extract_trajectory` | O(L) | O(L) for the returned path |
| `validate_trajectory` | O(L) | O(1) |
| `calculate_path_length` | O(1) | O(1) |
| `validate_value_map` | O(N) | O(1) |


## Testing commands, counts and actual results

Run on 5 December 2026 on `main` (commit `c8235d3`, which includes
Member 1's public planner) plus the new `tests/test_planner.py`,
with Python 3.11 and 3.13.

Commands executed:

    python -m unittest discover -s tests -p "test_planner.py" -v

    python -m unittest discover -s tests -p "test_*.py" -v

    python -m compileall -q grid.py data_loader.py planner.py queue_structure.py wavefront.py trajectory.py path_validation.py value_map_validation.py visualization.py benchmark.py test_environments.py main.py tests

### Test results

| Test suite | Passed | Failed |
|---|---:|---:|
| Coordinator contracts | 4 | 0 |
| Member 1 (grid, data loader) | 23 | 0 |
| Member 2 (queue, wavefront) | 12 | 0 |
| Trajectory and path validation | 21 | 0 |
| Value map validation | 9 | 0 |
| Public planner (end to end) | 18 | 0 |
| Total | 87 | 0 |

Python compilation passed. Member 4's test files contain no tests yet.

### Regression testing

The trajectory validator explicitly rejects NumPy
duration scalars (np.timedelta64), which may otherwise
pass NumPy integer-type checks.

Regression tests cover both day and nanosecond units.

Malformed path coordinates must be rejected by
returning False rather than raising a type-conversion
exception.

### Official environment integration

Both supplied environments are tested twice: by connecting the
internal functions directly (`tests/test_trajectory.py`) and
through the public `planner` (`tests/test_planner.py`). Both give:

| Property | Small example | Large maze |
|---|---:|---:|
| Start value | 21 | 2235 |
| Maximum label | 21 | 2286 |
| Optimal moves | 19 | 2233 |
| Trajectory coordinates | 20 | 2234 |
| Value map validation | True | True |
| Trajectory validation | True | True |

The tests also verify:

- Correct start and goal coordinates.
- Python integer values and coordinates.
- Deterministic results.
- Original environment immutability.
- Exact small reference value map.

### Public planner tests

`tests/test_planner.py` uses the real planner and checks every
successful output with both independent validators:

- Both official environments, including the raw `uint8` maze array.
- 1-based coordinate conversion on non-square maps and keyword arguments.
- Every start and goal pair on an open 3x4 grid (Chebyshev distance).
- Unreachable start, start equals goal, corner crossing and labels above 255.
- Movement priority: Up and Right before Upper right, Down before
  Lower right, Left before Lower left.
- NumPy grid and coordinate integer types, input immutability,
  independent results and no printed output.
- `ValueError` for invalid maps and invalid start coordinates.

## Challenges, debugging and limitations

### Dependency integration

Initially, some shared grid utilities were unavailable
on the feature branch. The branch has now been
synchronized with main.

Member 1's grid utilities and environment loaders,
together with Member 2's BFS algorithm, are available
and covered by direct integration tests.

### Independent distance verification

Checking only that every reached cell has a neighbor
labelled v - 1 is insufficient.

A corrupted map may satisfy this condition while
ignoring a shorter route.

The validator therefore also checks that adjacent
reached labels differ by at most one and that no
reached cell touches an unreachable free cell.

### Coordinate validation

Negative Python indices can silently wrap around
to the opposite side of a sequence.

Coordinates are checked before indexing.

Python booleans and NumPy duration scalars are not
valid integer coordinates and are explicitly rejected.

### Remaining limitations

Trajectory validation assumes that the original
grid, value map and supplied endpoints are valid.

The independent value map validator can be called
first when value map correctness is uncertain.

Trajectory extraction detects corruption along
the selected route; it is not a replacement for
complete value map validation.

Visualization and experimental evaluation (Member 4)
are not covered by these tests.

The final coordinate-validation correction and
official environment integration tests were
completed with coordinator assistance.



## AI assistance / disclosure if required by instructor

The original implementation, unit tests and
documentation were drafted with Claude.

The coordinator subsequently assisted with code
review, malformed-coordinate validation,
regression testing and official environment
integration testing using ChatGPT.

The final public planner tests in `tests/test_planner.py`
and the related notes were drafted with Claude.

All contributors must review and understand their
respective contributions and follow the
instructor's AI disclosure requirements.


## Video demonstration notes

1. Show the tie-break example: 3x3 open grid, goal `(0, 2)`, start `(2, 1)`; Up is chosen before Upper right.
2. Explain the safe-move argument with the labels along that path.
3. Corrupt one label and show `validate_value_map` returning `False`.
4. Run the two Member 3 test files.
5. Run `tests/test_planner.py` and show both official cases through the public planner.
