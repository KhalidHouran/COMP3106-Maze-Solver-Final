"""Grid environment for risk-aware maze search."""

from dataclasses import dataclass
import random

# Positions are represented as (row, column).
Position = tuple[int, int]

# Walls are represented by -1; traversable cells have risk values from 0 to 5.
WALL = -1


@dataclass(frozen=True)
class Maze:
    """Represents a maze, including its grid, starting point and goal."""

    grid: tuple[tuple[int, ...], ...]
    start: Position
    goal: Position

    @property
    def rows(self) -> int:
        return len(self.grid)

    @property
    def cols(self) -> int:
        return len(self.grid[0])

    def passable(self, position: Position) -> bool:
        """Check whether a position is within the maze and is not a wall."""
        row, col = position

        return (
            0 <= row < self.rows
            and 0 <= col < self.cols
            and self.grid[row][col] != WALL
        )

    def neighbors(self, position: Position) -> list[Position]:
        """Return all valid neighboring positions."""
        row, col = position

        # The agent can move in four directions, but not diagonally.
        candidates = [
            (row - 1, col),
            (row + 1, col),
            (row, col - 1),
            (row, col + 1),
        ]

        return [cell for cell in candidates if self.passable(cell)]

    def risk(self, position: Position) -> int:
        """Return the hazard score of a traversable cell."""
        row, col = position

        if not self.passable(position):
            raise ValueError("Risk is defined only for traversable cells.")

        return self.grid[row][col]


def random_maze(size: int, wall_density: float, seed: int) -> Maze:
    """Generate a reproducible random maze without forcing solvability."""

    if size < 2 or not 0 <= wall_density <= 1:
        raise ValueError("Invalid maze size or wall density.")

    # Using a fixed seed allows every algorithm to be tested on the same maze.
    rng = random.Random(seed)

    start = (0, 0)
    goal = (size - 1, size - 1)

    # Exclude the starting and ending positions from possible wall locations.
    cells = [
        (row, col)
        for row in range(size)
        for col in range(size)
        if (row, col) not in (start, goal)
    ]

    # Calculate the number of walls based on the selected wall density.
    wall_count = min(round(size * size * wall_density), len(cells))
    walls = set(rng.sample(cells, wall_count))

    # Assign walls and random hazard scores.
    # The starting point and goal always have a hazard score of zero.
    grid = tuple(
        tuple(
            0 if (row, col) in (start, goal)
            else WALL if (row, col) in walls
            else rng.randint(0, 5)
            for col in range(size)
        )
        for row in range(size)
    )

    # Unsolvable mazes are retained for evaluating search success rates.
    return Maze(grid, start, goal)


def risk_tradeoff_maze() -> Maze:
    """Create a maze with a short risky route and a longer safe route."""

    # This scenario demonstrates how increasing the risk penalty
    # can encourage the agent to choose a longer but safer path.
    return Maze(
        grid=(
            (-1, -1, -1, -1, -1, -1, -1),
            (0, 5, 5, 5, 5, 5, 0),
            (0, 0, 0, 0, 0, 0, 0),
        ),
        start=(1, 0),
        goal=(1, 6),
    )


def narrow_corridor_maze() -> Maze:
    """Create a maze with a single winding corridor."""

    # This scenario tests whether the algorithms can navigate
    # a restricted environment with limited alternative routes.
    return Maze(
        grid=(
            (0, 0, -1, -1, -1, -1, -1),
            (-1, 0, -1, -1, -1, -1, -1),
            (-1, 0, 0, 2, 0, 0, -1),
            (-1, -1, -1, -1, -1, 0, -1),
            (-1, -1, -1, -1, -1, 0, 0),
        ),
        start=(0, 0),
        goal=(4, 6),
    )