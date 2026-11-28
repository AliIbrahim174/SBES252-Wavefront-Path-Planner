# SBES252 — Wavefront Path Planner

Cairo University, Faculty of Engineering · Algorithms in Medicine · Project 01 · due 8 December 2026.

**Starter repository only.** All production algorithms and member tests are intentionally unimplemented. The sample input and expected value-map fixture are verified reference data, not a solution. The initial GitHub setup is performed by the coordinator.

## Start here

- [Project implementation guide](docs/PROJECT_GUIDE.md): requirements, detailed roles, frozen contracts, dependencies, test cases and Git workflow.
- [AGENTS.md](AGENTS.md): required instructions for AI assistants and all contributors.
- [Official project statement](docs/SBES%20252%20-%20Project%201.pdf) and [data](data/README.md).
- [GitHub setup instructions](docs/GITHUB_SETUP.md): coordinator only.

| Member | Branch | Responsibility |
|---|---|---|
| M1 | feature/grid-planner | Grid, loaders, integration |
| M2 | feature/bfs-wavefront | FIFO queue, BFS wavefront |
| M3 | feature/trajectory-validation | Path extraction, independent validation |
| M4 | feature/visualization-benchmark | Plotting, synthetic cases, benchmarking, demo |

All changes to main go through reviewed pull requests. Coordinator `@AliIbrahim174` reviews, resolves cross-owner conflicts and merges; no auto-merge. Do not develop on main. See guide for staged integration and the exception that the coordinator's own PR needs another eligible reviewer.

## Local setup

Python 3.11+, create and activate a virtual environment, then:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py' -v
# Once all members' implementations have been integrated:
python main.py
```

The four coordinator-owned starter checks verify contracts and fixtures, not the unimplemented algorithms. Member-owned test files are placeholders. Do not run the demo until the required functions are implemented.
