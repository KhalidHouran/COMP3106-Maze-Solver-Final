# Intelligent Maze-Solving Agent Using Risk-Aware Graph Search

**Course:** COMP 3106 – Introduction to Artificial Intelligence  
**Semester:** Fall 2026  
**Authors:** Khalid Houran(101334240) and Ziaad Alim(101334049)

## Project Overview

This project is an intelligent maze solving agent that will demonstrate the comparison of classical graph search algorithms in environments where there are obstacles and different levels of risk. The aim is to explore the compromise of path length and hazard exposure (on one hand) and weighted path cost and computation efficiency (on the other).

The traditional maze solving applications, in comparison, are mainly based on finding the shortest path, while in this implementation, the importance of hazard avoidance is given to the user.

## Search Algorithms

- **Breadth-First Search (BFS):** Displays a path with the least number of steps, but without taking into account the hazard costs.
- **Uniform Cost Search (UCS):** Search for a path which has minimum total weighted movement cost.
- **A* Search:** It uses the accumulated path cost and Manhattan distance to direct the search towards the goal.

## Risk Model

Each traversable cell has an integer hazard score between 0 and 5.

The cost of entering a cell is calculated as:

`c(v) = 1 + lambda × r(v)`

Where:

- `r(v)` is the hazard score of the destination cell.
- `lambda` is the nonnegative risk weight.
- `1` is the baseline movement cost.

The risk weight of zero puts the greatest emphasis on path length, and higher weights put a greater emphasis on hazard avoidance in UCS and A*.

## Features

- Graphical interface with Tkinter that is interactive.
- Adjustable risk weight.
- Choice of BFS, UCS and A* algorithm.
- Reproducible random maze generation.
- Support for 20×20 and 40×40 grids.
- Adjustable wall densities of 10%, 20% and 30%.
- Two manually developed demonstration scenarios.
- Visualization of wall, hazards, expanded states and solution paths.
- Automated correctness testing.
- Automated experimental validation.
- Exporting data to CSV and creating performance graphs.

## Installation

Python 3.10 or later is recommended. Tkinter must also be available in the Python installation.

Clone the repository:

```bash
git clone https://github.com/KhalidHouran/COMP3106-Risk-Aware-Maze-Solver.git
cd COMP3106-Risk-Aware-Maze-Solver
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

Launch the graphical interface:

```bash
python main.py
```

1. Choose a maze situation.
2. Set the size of the grid, density of the walls and the seed for random mazes.
3. Click Load Maze.
4. Select a search algorithm and risk weight.
5. Click Run Search.
6. Review the solution process and results.

## Running Automated Tests

Execute the correctness test suite:

```bash
python -m pytest -v
```

The test suite contains 84 automated tests covering:

- Known optimal solutions.
- Risk-aware path selection.
- Path validity and costs calculations.
- Unsolvable mazes.
- Start and goal in the same position.
- Invalid risk weights.
- Reproducible maze generation.
- Agreement between UCS and a* optimal costs.
- Shortest-path behaviour for zero risk weight.

## Experimental Validation

Run the experiments:

```bash
python experiments.py
```

The experimental setup consists of:

- 2 grid sizes.
- 3 wall densities.
- 30 random seeds for each configuration.
- 3 risk weights.
- 3 search algorithms.

There are 180 different maze configurations and 1620 search trials examined.

The following recorded performance metrics include:

- Path length.
- Hazard exposure.
- Total weighted path cost.
- Nodes expanded.
- Execution time.
- Success rate.

In the experiment unsolvable mazes are kept. Path-related metric missing (not available) is not included in the path-quality averages; path-related metric failed is included in the success-rate calculations and computational performance measurement.

## Generating Performance Graphs

After running the experiments, execute:

```bash
python plots.py
```

This generates 11 performance graphs, including average comparisons and boxplots illustrating metric distributions.

## Experimental Results

The completed experimental run produced:

| Measurement | Result |
|-------------|-------:|
| Automated correctness tests passed | 84 |
| Maze configurations evaluated | 180 |
| Total search trials | 1,620 |
| Successful searches | 1,224 |
| Unsuccessful searches | 396 |
| Overall success rate | 75.56% |
| Performance graphs generated | 11 |

All experimental consistency checks passed.

Execution times may vary depending on hardware and system workload.

## Project Structure

```text
COMP3106-Risk-Aware-Maze-Solver/
├── main.py
├── maze.py
├── search.py
├── visualization.py
├── experiments.py
├── plots.py
├── requirements.txt
├── README.md
├── .gitignore
├── tests/
│   └── test_search.py
└── results/
    ├── raw_results.csv
    ├── summary_results.csv
    └── graphs/
```

## Limitations

Current implementation: It is assumed that the grid is static, fully observable, and that movement is allowed in four directions, with the hazard cost always being nonnegative. The hazard values are not measured in a real world environment.

Future implementation of dynamic obstacle detection and path replanning is possible.

## Acknowledgements

This was created for a course project in COMP 3106 – Introduction to Artificial Intelligence at Carleton University, Fall 2026.
