
# Project Documentation

Technical documentation for the SBES252 Wavefront Path Planner.

[Return to project overview](../README.md)

## Getting Started

| Resource | Description |
|---|---|
| [Project README](../README.md) | Project overview, architecture, installation and execution |
| [Official assignment](SBES%20252%20-%20Project%201.pdf) | Original academic requirements |
| [Data documentation](../data/README.md) | Input environments and reference fixtures |

## Technical Contributions

The project is divided into four integrated components.

| Component | Contributor | Technical documentation |
|---|---|---|
| Grid and planner integration | @AliIbrahim174 | [Member 1](member-1.md) |
| FIFO queue and BFS | @Ahmedattay | [Member 2](member-2.md) |
| Trajectory and correctness verification | @Nabolya | [Member 3](member-3.md) |
| Visualization and experimental evaluation | @rreemmkk0044 | [Member 4](member-4.md) |

Each contribution document describes implementation decisions,
algorithm complexity, testing, challenges, limitations and
applicable contribution disclosures.

## Experimental Results

| Resource | Description |
|---|---|
| [Small environment](../results/small_environment.png) | Original small grid |
| [Small value map](../results/small_value_map.png) | Complete BFS distance labels |
| [Small trajectory](../results/small_trajectory.png) | Optimal 19-move trajectory |
| [Large maze](../results/big_maze_environment.png) | Original 242 × 242 maze |
| [Large value map](../results/big_maze_value_map.png) | Complete maze distance labels |
| [Large trajectory](../results/big_maze_trajectory.png) | Optimal 2233-move trajectory |
| [Benchmark measurements](../results/benchmark_results.csv) | Recorded experimental data |
| [Runtime comparison](../results/runtime_comparison.png) | Empirical performance analysis |

## Engineering and Development Records

| Document | Purpose |
|---|---|
| [Project implementation guide](PROJECT_GUIDE.md) | Shared interfaces, algorithm contracts and original development plan |
| [Contributor instructions](../AGENTS.md) | Development responsibilities and contribution guidelines |
| [Initial GitHub setup](GITHUB_SETUP.md) | Historical repository initialization procedure |

The initial setup procedure is retained for historical reference.
It is not required to install or execute the completed project.

## Verification

The completed project includes 127 automated tests covering
individual components and end-to-end planner behavior.

The test suite and both official environment demonstrations
have passed under Python 3.11 and Python 3.13.

[View automated verification](https://github.com/AliIbrahim174/SBES252-Wavefront-Path-Planner/actions)

## Academic Deliverables

The final technical report and recorded demonstration accompany
the coursework submission.

This documentation preserves the project's technical decisions,
development history and individual contributions.
