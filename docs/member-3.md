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
| `tests/test_planner.py` | end-to-end tests (pending planner integration) |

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

```bash
python -m unittest discover -s tests -p test_trajectory.py -v
python -m unittest discover -s tests -p test_value_map_validation.py -v
python -m unittest discover -s tests -p test_planner.py -v   # after integration
```

Run on 3 December 2026 with Python 3.11 and 3.13, on a temporary copy of `main` (commit `816cfd2`) plus the Member 3 files:

| Test file | Tests | Result |
|---|---:|---|
| `test_trajectory.py` | 18 | all pass |
| `test_value_map_validation.py` | 9 | all pass |
| `test_planner.py` | 11 | **pending**: 23 errors (including subtests), all `NotImplementedError` from M1's `planner` |

Extraction on the small reference value map (`data/expected_small_value_map.txt`) from internal `(12, 1)` to `(2, 17)` gives 20 cells (19 moves), accepted by `validate_trajectory`.

Run on 4 December 2026 with Python 3.11, on a temporary copy of `main` (commit `c63e3e3`, which includes M2's queue and BFS) plus the Member 3 files:

- All tests except `test_planner.py`: 66 of 66 pass.
- BFS, extraction and both validators called directly (without `planner`):

| Map | Start value | Largest value | Moves | `validate_value_map` | `validate_trajectory` |
|---|---:|---:|---:|---|---|
| Small | 21 | 21 | 19 | True | True |
| Large maze | 2235 | 2286 | 2233 | True | True |

The end-to-end tests through `planner` are still pending.

## Challenges, debugging and limitations

- The branch was one commit behind `main`: its `grid.py` was still a stub, so the tests need `main` merged in first.
- Checking only "every cell has a `v - 1` neighbor" is not enough: a map can pass it and still ignore a shortcut. The "neighbors differ by at most 1" rule catches this (`test_gap_between_neighbors_with_parents`).
- Negative indexes silently wrap in Python, so path cells are bounds-checked before indexing.
- Limitations: `validate_trajectory` trusts the value map; `extract_trajectory` only detects corruption along the route it follows; grid and endpoints are assumed valid.

## AI assistance / disclosure if required by instructor

The code, tests and this document were drafted with an AI agent (Claude). Member 3 must review and understand them, and follow any instructor disclosure rule.

## Video demonstration notes

1. Show the tie-break example: 3x3 open grid, goal `(0, 2)`, start `(2, 1)`; Up is chosen before Upper right.
2. Explain the safe-move argument with the labels along that path.
3. Corrupt one label and show `validate_value_map` returning `False`.
4. Run the two Member 3 test files.
5. After integration, show both official cases with the validators.
