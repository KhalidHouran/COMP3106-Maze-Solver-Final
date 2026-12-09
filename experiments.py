"""Automated experimental evaluation of the search algorithms."""

from pathlib import Path

import pandas as pd

from maze import random_maze
from search import bfs, ucs, astar


# Experimental parameters defined in the project proposal.
GRID_SIZES = [20, 40]
WALL_DENSITIES = [0.1, 0.2, 0.3]
RISK_WEIGHTS = [0, 1, 3]
SEEDS = range(30)

ALGORITHMS = {
    "BFS": bfs,
    "UCS": ucs,
    "A*": astar
}

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def validate_results(results, weight):
    """Check that the algorithms produce consistent results."""

    bfs_result = results["BFS"]
    ucs_result = results["UCS"]
    astar_result = results["A*"]

    # All three algorithms must agree on whether a solution exists.
    assert bfs_result.success == ucs_result.success
    assert ucs_result.success == astar_result.success

    if bfs_result.success:

        # UCS and A* must find the same optimal weighted cost.
        assert ucs_result.total_cost == astar_result.total_cost

        # Weighted search must not produce a higher cost than BFS.
        assert ucs_result.total_cost <= bfs_result.total_cost

        # BFS must find a minimum-length path.
        assert bfs_result.path_length <= ucs_result.path_length
        assert bfs_result.path_length <= astar_result.path_length

        # With no risk penalty, all algorithms minimize distance.
        if weight == 0:
            assert bfs_result.path_length == ucs_result.path_length
            assert bfs_result.path_length == astar_result.path_length


def run_experiments():
    """Evaluate every algorithm on the same fixed-seed mazes."""

    records = []
    maze_count = 0

    for size in GRID_SIZES:
        for density in WALL_DENSITIES:

            print(
                f"Testing {size}x{size} mazes "
                f"with {density:.0%} wall density..."
            )

            for seed in SEEDS:

                # Generate each maze once and reuse it for every search.
                maze = random_maze(size, density, seed)
                maze_count += 1

                for weight in RISK_WEIGHTS:

                    results = {}

                    for name, algorithm in ALGORITHMS.items():

                        result = algorithm(maze, weight)
                        results[name] = result

                        # Store the configuration and measured metrics.
                        records.append({
                            "grid_size": size,
                            "wall_density": density,
                            "seed": seed,
                            "risk_weight": weight,
                            "algorithm": name,
                            "success": result.success,
                            "path_length": result.path_length,
                            "hazard_exposure": result.hazard_exposure,
                            "total_cost": result.total_cost,
                            "nodes_expanded": result.nodes_expanded,
                            "runtime_ms": result.runtime_ms
                        })

                    # Verify correctness throughout the experiment.
                    validate_results(results, weight)

    dataframe = pd.DataFrame(records)

    print(f"\nMazes evaluated: {maze_count}")
    print(f"Experimental runs: {len(dataframe)}")

    expected_runs = (
        len(GRID_SIZES)
        * len(WALL_DENSITIES)
        * len(SEEDS)
        * len(RISK_WEIGHTS)
        * len(ALGORITHMS)
    )

    assert len(dataframe) == expected_runs

    return dataframe


def summarize_results(dataframe):
    """Calculate aggregate performance statistics."""

    # Failed searches have missing path-related metrics.
    # Pandas excludes those values when calculating path averages.
    # Runtime and expanded nodes include both successful and failed runs.
    summary = dataframe.groupby(
        [
            "grid_size",
            "wall_density",
            "risk_weight",
            "algorithm"
        ],
        as_index=False
    ).agg(
        total_runs=("success", "size"),
        successful_runs=("success", "sum"),
        success_rate=("success", "mean"),
        mean_path_length=("path_length", "mean"),
        mean_hazard_exposure=("hazard_exposure", "mean"),
        mean_total_cost=("total_cost", "mean"),
        mean_nodes_expanded=("nodes_expanded", "mean"),
        mean_runtime_ms=("runtime_ms", "mean"),
        std_path_length=("path_length", "std"),
        std_hazard_exposure=("hazard_exposure", "std"),
        std_total_cost=("total_cost", "std"),
        std_nodes_expanded=("nodes_expanded", "std"),
        std_runtime_ms=("runtime_ms", "std"),
        median_runtime_ms=("runtime_ms", "median")
    )

    # Convert the success rate into a percentage.
    summary["success_rate"] *= 100

    return summary


def main():
    """Run experiments and export raw and summarized results."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("RISK-AWARE MAZE SOLVER - EXPERIMENTAL VALIDATION")
    print("=" * 60)

    dataframe = run_experiments()
    summary = summarize_results(dataframe)

    raw_file = RESULTS_DIR / "raw_results.csv"
    summary_file = RESULTS_DIR / "summary_results.csv"

    dataframe.to_csv(raw_file, index=False)
    summary.to_csv(summary_file, index=False)

    successful = int(dataframe["success"].sum())
    unsuccessful = len(dataframe) - successful

    print(f"Successful searches: {successful}")
    print(f"Unsuccessful searches: {unsuccessful}")
    print(f"Summary configurations: {len(summary)}")

    print("\nAll experimental consistency checks passed.")

    print("\nResults saved to:")
    print(raw_file)
    print(summary_file)

    print("\nExperiment completed successfully.")


if __name__ == "__main__":
    main()