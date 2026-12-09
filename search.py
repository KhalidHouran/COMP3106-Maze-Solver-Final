"""Search algorithms for the risk-aware maze-solving agent."""

from collections import deque
from dataclasses import dataclass
from heapq import heappush, heappop
from itertools import count
from math import isfinite
from time import perf_counter

from maze import Maze, Position


@dataclass
class SearchResult:
    """Stores the solution and performance metrics of a search."""

    algorithm: str
    success: bool
    path: list[Position]
    expanded: list[Position]
    path_length: int | None
    hazard_exposure: int | None
    total_cost: float | None
    nodes_expanded: int
    runtime_ms: float


def validate_risk_weight(risk_weight: float) -> None:
    """Ensure that the risk weight is finite and nonnegative."""

    if not isfinite(risk_weight) or risk_weight < 0:
        raise ValueError("Risk weight must be finite and nonnegative.")


def manhattan(position: Position, goal: Position) -> int:
    """Calculate the Manhattan distance between two positions."""

    return (
        abs(position[0] - goal[0])
        + abs(position[1] - goal[1])
    )


def movement_cost(
    maze: Maze,
    position: Position,
    risk_weight: float
) -> float:
    """Calculate the weighted cost of entering a cell."""

    return 1 + risk_weight * maze.risk(position)


def reconstruct_path(
    parent: dict[Position, Position | None],
    goal: Position
) -> list[Position]:
    """Recover the solution path using predecessor links."""

    path = []
    current = goal

    while current is not None:
        path.append(current)
        current = parent[current]

    # The path was reconstructed from goal to start.
    path.reverse()
    return path


def build_result(
    algorithm: str,
    maze: Maze,
    path: list[Position],
    expanded: list[Position],
    risk_weight: float,
    start_time: float
) -> SearchResult:
    """Calculate and store the performance metrics."""

    runtime_ms = (perf_counter() - start_time) * 1000

    # Unsolvable mazes have no valid path metrics.
    if not path:
        return SearchResult(
            algorithm=algorithm,
            success=False,
            path=[],
            expanded=expanded,
            path_length=None,
            hazard_exposure=None,
            total_cost=None,
            nodes_expanded=len(expanded),
            runtime_ms=runtime_ms
        )

    path_length = len(path) - 1

    # Exclude the starting cell because the agent does not enter it.
    hazard_exposure = sum(
        maze.risk(position) for position in path[1:]
    )

    total_cost = path_length + risk_weight * hazard_exposure

    return SearchResult(
        algorithm=algorithm,
        success=True,
        path=path,
        expanded=expanded,
        path_length=path_length,
        hazard_exposure=hazard_exposure,
        total_cost=total_cost,
        nodes_expanded=len(expanded),
        runtime_ms=runtime_ms
    )


def bfs(maze: Maze, risk_weight: float = 0) -> SearchResult:
    """Breadth-First Search: minimize the number of steps."""

    validate_risk_weight(risk_weight)
    start_time = perf_counter()

    # BFS uses a first-in, first-out queue.
    frontier = deque([maze.start])
    parent = {maze.start: None}
    expanded = []

    while frontier:
        current = frontier.popleft()
        expanded.append(current)

        if current == maze.goal:
            path = reconstruct_path(parent, current)

            return build_result(
                "BFS", maze, path, expanded,
                risk_weight, start_time
            )

        for neighbor in maze.neighbors(current):

            # The parent dictionary also tracks discovered cells.
            if neighbor not in parent:
                parent[neighbor] = current
                frontier.append(neighbor)

    return build_result(
        "BFS", maze, [], expanded,
        risk_weight, start_time
    )


def weighted_search(
    maze: Maze,
    risk_weight: float,
    use_heuristic: bool
) -> SearchResult:
    """Shared implementation for UCS and A* search."""

    validate_risk_weight(risk_weight)
    start_time = perf_counter()

    algorithm = "A*" if use_heuristic else "UCS"

    frontier = []
    tie_breaker = count()

    parent = {maze.start: None}
    best_cost = {maze.start: 0}
    expanded = []

    initial_priority = (
        manhattan(maze.start, maze.goal)
        if use_heuristic else 0
    )

    heappush(
        frontier,
        (initial_priority, next(tie_breaker), 0, maze.start)
    )

    while frontier:
        _, _, current_cost, current = heappop(frontier)

        # Ignore outdated queue entries when a cheaper path was found.
        if current_cost > best_cost[current]:
            continue

        expanded.append(current)

        if current == maze.goal:
            path = reconstruct_path(parent, current)

            return build_result(
                algorithm, maze, path, expanded,
                risk_weight, start_time
            )

        for neighbor in maze.neighbors(current):

            # g(n): accumulated weighted path cost.
            new_cost = current_cost + movement_cost(
                maze, neighbor, risk_weight
            )

            # Update the state only if the new path is cheaper.
            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                parent[neighbor] = current

                # A* uses Manhattan distance; UCS uses zero.
                heuristic = (
                    manhattan(neighbor, maze.goal)
                    if use_heuristic else 0
                )

                # UCS: f(n) = g(n)
                # A*:  f(n) = g(n) + h(n)
                priority = new_cost + heuristic

                heappush(
                    frontier,
                    (
                        priority,
                        next(tie_breaker),
                        new_cost,
                        neighbor
                    )
                )

    return build_result(
        algorithm, maze, [], expanded,
        risk_weight, start_time
    )


def ucs(maze: Maze, risk_weight: float = 0) -> SearchResult:
    """Uniform Cost Search: minimize the weighted path cost."""

    return weighted_search(maze, risk_weight, False)


def astar(maze: Maze, risk_weight: float = 0) -> SearchResult:
    """A* Search: minimize weighted cost using a heuristic."""

    return weighted_search(maze, risk_weight, True)