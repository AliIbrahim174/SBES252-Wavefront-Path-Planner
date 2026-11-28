# Mandatory instructions for AI agents and human contributors

Read [docs/PROJECT_GUIDE.md](docs/PROJECT_GUIDE.md) in full before coding. It is the source of truth for interfaces, movement semantics, tests and ownership. The official assignment takes precedence. This file is intentionally short; the guide contains exact contracts.

## First actions

1. Identify the member number and exact task from the human; do not infer ownership from an account name. If missing, ask.
2. Inspect `git status --short --branch`, `git branch --show-current`, current owned files and guide. If on main, do not edit; request permission to switch to the assigned branch. Preserve pre-existing work.
3. Only write paths below. Other modules are read-only; inspect their interfaces but never implement them. Stop and report cross-owner conflicts or incompatible contracts. Use local mocks/fixtures for missing dependencies, not production substitutes.

| Role | Branch | Writable paths |
|---|---|---|
| M1 | feature/grid-planner | grid.py, data_loader.py, planner.py, tests/test_grid.py, tests/test_data_loader.py, docs/member-1.md |
| M2 | feature/bfs-wavefront | queue_structure.py, wavefront.py, tests/test_queue.py, tests/test_wavefront.py, docs/member-2.md |
| M3 | feature/trajectory-validation | trajectory.py, path_validation.py, value_map_validation.py, tests/test_trajectory.py, tests/test_value_map_validation.py, tests/test_planner.py, docs/member-3.md |
| M4 | feature/visualization-benchmark | visualization.py, benchmark.py, test_environments.py, main.py, tests/test_visualization.py, tests/test_benchmark.py, docs/member-4.md, results/ (actual outputs only) |

Everything else is coordinator-owned, including this file, the guide, data, dependency list and .github. No unsolicited changes, signature edits, renames, reformatting other modules, dependencies, or contract changes. No built-in pathfinding/queue implementations. Preserve public 1-based and internal 0-based indexing, eight directions in exact order, unit cost, allowed corner crossing, and complete value map. Do not hardcode fixture results. No code copying from the JS example.

## Git and safety

- Never push to main, merge or approve a PR, enable auto-merge, force-push, reset, clean, or overwrite unrelated modifications. Do not change repository settings. No reading or exposing credentials. Commit/push/open PR only when the human explicitly authorizes it, and only on the assigned branch. Never stage all files; use explicit owned paths.
- If main changed or a conflict appears, report to the coordinator. Do not use blanket ours/theirs resolution. If a contract needs change, propose a separate reviewed issue/PR. Do not silently fix another member's code.
- Implement only requested scope, use explanatory comments, focused unittest tests and actual test runs. Do not remove or skip working tests to obtain green CI. Acknowledge not implemented dependencies and zero tests; never invent results.
- Final response to the member: changed files, algorithm/complexity, test commands/counts/results, assumptions, blockers and integration requirements. Human must review, understand and explain own code and comply with academic AI disclosure rules.
