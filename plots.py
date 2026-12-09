"""Generate performance graphs from the experimental results."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


RESULTS_DIR = Path(__file__).resolve().parent / "results"
GRAPHS_DIR = RESULTS_DIR / "graphs"

ALGORITHMS = ["BFS", "UCS", "A*"]
COLORS = {
    "BFS": "#2563eb",
    "UCS": "#ea580c",
    "A*": "#16a34a"
}

GRID_SIZES = [20, 40]
WALL_DENSITIES = [0.1, 0.2, 0.3]
RISK_WEIGHTS = [0, 1, 3]


def plot_comparison(summary, metric, ylabel, filename):
    """Compare average performance across experimental settings."""

    fig, axes = plt.subplots(
        2, 3,
        figsize=(15, 9),
        sharex=True
    )

    for row, size in enumerate(GRID_SIZES):
        for col, density in enumerate(WALL_DENSITIES):

            ax = axes[row][col]

            # Select results for one size and wall density.
            subset = summary[
                (summary["grid_size"] == size)
                & (summary["wall_density"] == density)
            ]

            for algorithm in ALGORITHMS:

                data = subset[
                    subset["algorithm"] == algorithm
                ].sort_values("risk_weight")

                ax.plot(
                    data["risk_weight"],
                    data[metric],
                    marker="o",
                    linewidth=2,
                    label=algorithm,
                    color=COLORS[algorithm]
                )

            ax.set_title(
                f"{size}x{size} | {density:.0%} walls"
            )

            ax.set_xlabel("Risk weight")
            ax.set_ylabel(ylabel)
            ax.set_xticks(RISK_WEIGHTS)
            ax.grid(alpha=0.25)

            if metric == "success_rate":
                ax.set_ylim(0, 105)

    handles, labels = axes[0][0].get_legend_handles_labels()

    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.94),
        ncol=3
    )

    fig.suptitle(
        f"{ylabel} by Search Algorithm",
        fontsize=18,
        fontweight="bold"
    )

    fig.tight_layout(rect=[0, 0, 1, 0.88])

    fig.savefig(
        GRAPHS_DIR / filename,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


def plot_distribution(raw, metric, ylabel, filename):
    """Compare distributions at the highest tested risk weight."""

    fig, axes = plt.subplots(
        2, 3,
        figsize=(15, 9)
    )

    for row, size in enumerate(GRID_SIZES):
        for col, density in enumerate(WALL_DENSITIES):

            ax = axes[row][col]

            # Use risk weight 3 to compare risk-sensitive behavior.
            subset = raw[
                (raw["grid_size"] == size)
                & (raw["wall_density"] == density)
                & (raw["risk_weight"] == 3)
            ]

            # Missing path metrics from unsuccessful searches
            # are excluded rather than treated as zero.
            distributions = [
                subset[
                    subset["algorithm"] == algorithm
                ][metric].dropna().to_numpy()
                for algorithm in ALGORITHMS
            ]

            boxes = ax.boxplot(
                distributions,
                patch_artist=True
            )

            for box, algorithm in zip(
                boxes["boxes"], ALGORITHMS
            ):
                box.set_facecolor(COLORS[algorithm])
                box.set_alpha(0.65)

            for median in boxes["medians"]:
                median.set_color("black")

            ax.set_xticks([1, 2, 3])
            ax.set_xticklabels(ALGORITHMS)

            ax.set_title(
                f"{size}x{size} | {density:.0%} walls"
            )

            ax.set_ylabel(ylabel)
            ax.grid(axis="y", alpha=0.25)

    fig.suptitle(
        f"{ylabel} Distribution (Risk Weight = 3)",
        fontsize=18,
        fontweight="bold"
    )

    fig.tight_layout(rect=[0, 0, 1, 0.94])

    fig.savefig(
        GRAPHS_DIR / filename,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


def main():
    """Read experimental results and generate all graphs."""

    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(RESULTS_DIR / "raw_results.csv")
    summary = pd.read_csv(
        RESULTS_DIR / "summary_results.csv"
    )

    # Generate average comparisons for all six metrics.
    comparisons = [
        (
            "mean_path_length",
            "Mean Path Length (Steps)",
            "path_length.png"
        ),
        (
            "mean_hazard_exposure",
            "Mean Hazard Exposure",
            "hazard_exposure.png"
        ),
        (
            "mean_total_cost",
            "Mean Weighted Cost",
            "weighted_cost.png"
        ),
        (
            "mean_nodes_expanded",
            "Mean Nodes Expanded",
            "nodes_expanded.png"
        ),
        (
            "mean_runtime_ms",
            "Mean Runtime (ms)",
            "runtime.png"
        ),
        (
            "success_rate",
            "Success Rate (%)",
            "success_rate.png"
        )
    ]

    for metric, ylabel, filename in comparisons:
        plot_comparison(
            summary, metric, ylabel, filename
        )
        print(f"Generated: {filename}")

    # Boxplots show variability beyond the average values.
    distributions = [
        (
            "path_length",
            "Path Length (Steps)",
            "path_length_distribution.png"
        ),
        (
            "hazard_exposure",
            "Hazard Exposure",
            "hazard_distribution.png"
        ),
        (
            "total_cost",
            "Weighted Cost",
            "cost_distribution.png"
        ),
        (
            "nodes_expanded",
            "Nodes Expanded",
            "nodes_distribution.png"
        ),
        (
            "runtime_ms",
            "Runtime (ms)",
            "runtime_distribution.png"
        )
    ]

    for metric, ylabel, filename in distributions:
        plot_distribution(
            raw, metric, ylabel, filename
        )
        print(f"Generated: {filename}")

    print("\nAll 11 performance graphs generated successfully.")
    print(f"Graphs saved to: {GRAPHS_DIR}")


if __name__ == "__main__":
    main()