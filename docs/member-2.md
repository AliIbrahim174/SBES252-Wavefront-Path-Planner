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

## Testing commands, counts and actual results

The tests below ran under the configured Python 3.14.0 interpreter. The bare
`python` command in this PowerShell session resolved to the Microsoft Store
alias, so the configured interpreter executable was invoked directly. Replace
`python` in the equivalent commands below with that executable in this shell.

`python -m unittest discover -s tests -p 'test_queue.py' -v` — 4 tests passed.

`python -m unittest discover -s tests -p 'test_wavefront.py' -v` — 6 tests
passed, including the supplied small reference map and a 300-cell corridor.

`python -m py_compile queue_structure.py wavefront.py tests\test_queue.py tests\test_wavefront.py` — passed.

`python -m unittest discover -s tests -p 'test_contracts.py' -k public_and_internal -v` — 1 signature-contract test passed.

The wavefront tests patch only the M1 grid-copy and ordered-neighbor utilities
with local fixtures because those dependency functions are still starter
stubs on this branch. Production `wavefront.py` imports the agreed M1
interfaces; integration against M1's implementation remains to be run after
that dependency is available.

## Challenges, debugging and limitations

The shared grid utilities are not implemented in the current branch. To keep
ownership boundaries intact, the wavefront unit tests use test-local stand-ins
and do not alter `grid.py`. The production API assumes a valid grid and a
valid 0-based goal as specified by the project contract.

## AI assistance / disclosure if required by instructor

AI-assisted implementation and tests; review and understand the contribution
and follow the instructor's disclosure requirements.

## Video demonstration notes

Explain the queue's non-reusable capacity, then trace one BFS level: a cell's
value is set before it is enqueued, and FIFO order ensures the first assigned
value is shortest. Demonstrate the complete small fixture and the long
corridor to show labels above 255.
