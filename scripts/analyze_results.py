"""
Analyze experiment_results.csv.

Usage:
    python scripts/analyze_results.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "experiment_results.csv"
OUTPUT = ROOT / "data" / "analysis"

OUTPUT.mkdir(parents=True, exist_ok=True)


def main():
    if not INPUT.exists():
        raise SystemExit(
            f"{INPUT} does not exist. Run run_experiment.py first."
        )

    df = pd.read_csv(INPUT)

    summary = (
        df.groupby("method")
        .agg(
            average_score=("score", "mean"),
            average_processing_time=("processing_time", "mean"),
        )
        .reset_index()
    )

    summary.to_csv(OUTPUT / "method_summary.csv", index=False)

    ax = summary.plot(
        x="method",
        y="average_score",
        kind="bar",
        legend=False,
        title="Average Score: Single LLM vs Cooperative Swarm",
    )
    ax.set_ylabel("Average score")
    ax.set_xlabel("")
    ax.figure.tight_layout()
    ax.figure.savefig(OUTPUT / "average_score_comparison.png", dpi=160)
    plt.close(ax.figure)

    ax = summary.plot(
        x="method",
        y="average_processing_time",
        kind="bar",
        legend=False,
        title="Average Processing Time",
    )
    ax.set_ylabel("Seconds")
    ax.set_xlabel("")
    ax.figure.tight_layout()
    ax.figure.savefig(OUTPUT / "processing_time_comparison.png", dpi=160)
    plt.close(ax.figure)

    print(summary.to_string(index=False))
    print(f"\nAnalysis written to {OUTPUT}")


if __name__ == "__main__":
    main()
