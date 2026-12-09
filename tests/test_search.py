"""Automated correctness tests for maze generation and search."""

import pytest

from maze import (
    Maze,
    WALL,
    random_maze,
    risk_tradeoff_maze,
    narrow_corridor_maze
)

from search import bfs, ucs, astar, manhattan


ALGORITHMS = [bfs, ucs, astar]


def verify_path(maze, result, risk_weight):
    """Verify that a successful path is legal and correctly scored."""

    assert result.success
    assert result.path[0] == maze.start
    assert result.path[-1] == maze.goal

    # Every position must be traversable.
    for position in result.path:
        assert maze.passable(position)

    # Consecutive positions must be adjacent.
    for current, following in zip(result.path, result.path[1:]):
        assert manhattan(current, following) == 1

    expected_length = len(result.path) - 1

    expected_hazard = sum(
        maze.risk(position)
        for position in result.path[1:]
    )

    expected_cost = (
        expected_length + risk_weight * expected_hazard
    )

    assert result.path_length == expected_length
    assert result.hazard_exposure == expected_hazard
    assert result.total_cost == pytest.approx(expected_cost)
    assert result.nodes_expanded == len(result.expanded)
    assert result.runtime_ms >= 0


@pytest.mark.parametrize("weight", [0, 1, 3])
def test_risk_tradeoff(weight):
    """Check the known shortest and safest routes."""

    maze = risk_tradeoff_maze()

    bfs_result = bfs(maze, weight)
    ucs_result = ucs(maze, weight)
    astar_result = astar(maze, weight)

    # BFS always chooses the six-step route.
    assert bfs_result.path_length == 6
    assert bfs_result.hazard_exposure == 25
    assert bfs_result.total_cost == 6 + weight * 25

    for result in [ucs_result, astar_result]:

        if weight == 0:
            assert result.path_length == 6
            assert result.hazard_exposure == 25
            assert result.total_cost == 6

        else:
            assert result.path_length == 8
            assert result.hazard_exposure == 0
            assert result.total_cost == 8

    for result in [bfs_result, ucs_result, astar_result]:
        verify_path(maze, result, weight)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_narrow_corridor(algorithm):
    """All algorithms must find the single available route."""

    maze = narrow_corridor_maze()
    result = algorithm(maze, 3)

    assert result.success
    assert result.path_length == 10
    assert result.hazard_exposure == 2
    assert result.total_cost == 16

    verify_path(maze, result, 3)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_unsolvable_maze(algorithm):
    """Search must terminate correctly when no route exists."""

    maze = Maze(
        grid=(
            (0, WALL),
            (WALL, 0)
        ),
        start=(0, 0),
        goal=(1, 1)
    )

    result = algorithm(maze, 3)

    assert not result.success
    assert result.path == []
    assert result.path_length is None
    assert result.hazard_exposure is None
    assert result.total_cost is None
    assert result.nodes_expanded == 1


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_start_equals_goal(algorithm):
    """No movement is necessary when the start is the goal."""

    maze = Maze(
        grid=((0,),),
        start=(0, 0),
        goal=(0, 0)
    )

    result = algorithm(maze, 3)

    assert result.success
    assert result.path_length == 0
    assert result.hazard_exposure == 0
    assert result.total_cost == 0

    verify_path(maze, result, 3)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize(
    "weight",
    [-1, float("inf"), float("-inf"), float("nan")]
)
def test_invalid_risk_weight(algorithm, weight):
    """Reject invalid values for the risk penalty."""

    with pytest.raises(ValueError):
        algorithm(risk_tradeoff_maze(), weight)


@pytest.mark.parametrize("size", [20, 40])
@pytest.mark.parametrize("density", [0.1, 0.2, 0.3])
def test_random_maze_generation(size, density):
    """Verify maze dimensions, wall density and reproducibility."""

    maze = random_maze(size, density, 42)
    repeated_maze = random_maze(size, density, 42)

    assert maze == repeated_maze
    assert maze.rows == size
    assert maze.cols == size

    assert maze.passable(maze.start)
    assert maze.passable(maze.goal)
    assert maze.risk(maze.start) == 0
    assert maze.risk(maze.goal) == 0

    wall_count = sum(
        value == WALL
        for row in maze.grid
        for value in row
    )

    assert wall_count == round(size * size * density)

    # All cells must contain valid wall or hazard values.
    for row in maze.grid:
        for value in row:
            assert WALL <= value <= 5


@pytest.mark.parametrize("size", [20, 40])
@pytest.mark.parametrize("density", [0.1, 0.2, 0.3])
@pytest.mark.parametrize("weight", [0, 1, 3])
@pytest.mark.parametrize("seed", [0, 1, 42])
def test_random_maze_search(size, density, weight, seed):
    """Compare the algorithms on reproducible random mazes."""

    maze = random_maze(size, density, seed)

    bfs_result = bfs(maze, weight)
    ucs_result = ucs(maze, weight)
    astar_result = astar(maze, weight)

    # All complete search algorithms must agree on reachability.
    assert bfs_result.success == ucs_result.success
    assert ucs_result.success == astar_result.success

    if bfs_result.success:

        for result in [bfs_result, ucs_result, astar_result]:
            verify_path(maze, result, weight)

        # UCS and A* must agree on the optimal weighted cost.
        assert ucs_result.total_cost == pytest.approx(
            astar_result.total_cost
        )

        # Weighted search cannot have a worse optimal cost than BFS.
        assert ucs_result.total_cost <= bfs_result.total_cost

        # BFS must produce a minimum-length path.
        assert bfs_result.path_length <= ucs_result.path_length
        assert bfs_result.path_length <= astar_result.path_length

        # With no risk penalty, all methods minimize distance.
        if weight == 0:
            assert bfs_result.path_length == ucs_result.path_length
            assert bfs_result.path_length == astar_result.path_length

    else:
        for result in [bfs_result, ucs_result, astar_result]:
            assert result.path == []
            assert result.total_cost is None