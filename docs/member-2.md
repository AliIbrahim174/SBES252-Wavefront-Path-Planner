# Member 2 — contribution notes

Implemented `queue_structure.py` and `wavefront.py`, with focused tests in
`tests/test_queue.py` and `tests/test_wavefront.py`. This contribution owns the
bounded FIFO queue and complete goal-rooted BFS value map.

## Responsibilities and files

The queue and wavefront modules are Member 2's assigned responsibilities.

## Design and pseudocode

The queue uses a fixed list plus monotonically increasing `front` and `rear`
indices (`rear` is the next unused position). `enqueue` writes at `rear`;
`dequeue` reads and clears `front`, then advances it. The list is never shifted
and dequeued slots are not reused. Consequently, capacity measures total
enqueues, not current occupancy. This one-pass behavior is suitable for BFS:
each cell is discovered and enqueued at most once.

Wavefront pseudocode:

```text
values = independent copy of grid
mark goal as 2 and enqueue goal
while queue is not empty:
    cell = dequeue
    for each in-bounds neighbor in shared direction order:
        if neighbor value is 0:
            set neighbor value to cell value + 1
            enqueue neighbor
return values
```

Only zero-valued cells are discovered. Marking before enqueue prevents
duplicate entries; obstacles and disconnected free cells remain 1 and 0.
Traversal continues until the queue is empty, so the result covers the full
reachable region rather than only a requested start.

## Course references

This applies graph traversal and FIFO queues from Lecture 7 and Tutorial 7.
Each grid cell is a vertex; the ordered eight in-bounds neighbors define its
edges. Every edge costs one move, including diagonals.

## Correctness and complexity

At the start, the goal is the only queued cell and has value 2. FIFO order
processes cells by nondecreasing distance from the goal. When a cell with value
`d + 2` is removed, each still-undiscovered traversable neighbor is assigned
`d + 3` before being queued. Thus newly assigned cells are exactly one edge
farther away. By induction over BFS levels, every reachable cell receives its
shortest distance plus 2; obstacles stay 1 and unreachable cells stay 0.

For `R` rows and `C` columns, map copy and queue allocation use O(RC) time and
space. Every reachable cell is enqueued once, and each dequeued cell checks at
most eight neighbors, so propagation is O(V+E), with E <= 4V. Total time and
space, including the independent result map and fixed queue, are O(RC). Queue
enqueue, dequeue, emptiness and size operations are O(1).


### Comparison with repeated full-grid scanning

Let N = R * C and D be the maximum shortest-path
distance from the goal to any reachable cell.

A repeated full-grid scanning approach examines
all N cells for each wavefront distance level.

Its worst-case running time is O(N * (D + 1)).
In a long corridor or maze, D can grow linearly
with N, producing O(N^2) worst-case time.

The FIFO BFS approach avoids repeated full-grid
scanning by processing each discovered cell once.

Each processed cell examines at most eight neighbors.

| Algorithm | Worst-case time |
|---|---|
| FIFO BFS wavefront | O(RC) |
| Repeated full-grid scanning | O(RC * (D + 1)) |
| Repeated scanning when D = O(RC) | O((RC)^2) |

Therefore, FIFO BFS is more efficient for large
environments with long shortest-path distances.

This comparison is theoretical. No alternative
production scanning algorithm was implemented.



## Testing commands, counts and actual results

The feature branch was synchronized with main after
Member 1's grid utilities and environment loaders
were merged.

The temporary grid-utility mocks were removed.
All wavefront tests now use the real copy_map()
and get_neighbors() functions.

Commands executed:

    python -m unittest discover -s tests -p "test_queue.py" -v

    python -m unittest discover -s tests -p "test_wavefront.py" -v

    python -m unittest discover -s tests -p "test_*.py" -v

    python -m compileall -q grid.py data_loader.py queue_structure.py wavefront.py tests

### Integration test results

| Test suite | Passed | Failed |
|---|---:|---:|
| Queue | 4 | 0 |
| Wavefront | 8 | 0 |
| Member 1 | 23 | 0 |
| Coordinator contracts | 4 | 0 |
| Total | 39 | 0 |

Python compilation passed.

The original six wavefront tests were preserved.
Two additional tests were introduced:

- A NumPy uint8 corridor to verify integer overflow
  prevention using the real grid-copy implementation.
- The original 242 x 242 MATLAB maze to verify
  complete BFS propagation and integration with
  Member 1's environment loader.

### Large maze verification

| Metric | Observed value |
|---|---:|
| Rows | 242 |
| Columns | 242 |
| Goal value | 2 |
| Start value | 2235 |
| Maximum label | 2286 |
| Unreachable free cells | 0 |

The original map remains unchanged, and the value
map contains independent rows of Python integers.

Full public-planner and trajectory tests remain
outside Member 2's responsibility.


## Challenges, debugging and limitations

The initial wavefront tests used test-local stand-ins
because Member 1's shared grid utilities were not
yet available on this feature branch.

After synchronization with main, those stand-ins
were removed and the wavefront algorithm was tested
against the actual shared utilities.

The production API assumes a valid grid and a valid
zero-based goal, as specified by the project contract.

Input validation belongs to Member 1.

Trajectory extraction and independent output
validation belong to Member 3.

The queue intentionally does not reuse dequeued slots.
This is sufficient for BFS because every traversable
cell is discovered and enqueued at most once.

The complete public-planner integration remains
dependent on Members 1 and 3.

The final integration-test and documentation updates
were completed with coordinator assistance.

## AI assistance / disclosure if required by instructor

AI-assisted implementation and tests; review and understand the contribution
and follow the instructor's disclosure requirements.

## Video demonstration notes

Explain the queue's non-reusable capacity, then trace one BFS level: a cell's
value is set before it is enqueued, and FIFO order ensures the first assigned
value is shortest. Demonstrate the complete small fixture and the long
corridor to show labels above 255.
