"""
Run a reproducible comparison between:
1. one general-purpose LLM call
2. the cooperative swarm workflow

The backend must be running.

Usage:
    python scripts/run_experiment.py
"""

import csv
import os
import time
from pathlib import Path

import httpx

BASE_URL = os.getenv("SWARM_API_URL", "http://localhost:8000")
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "experiment_results.csv"

QUERIES = [
    "What are the advantages and disadvantages of cloud computing?",
    "Explain supervised and unsupervised learning.",
    "What is the role of Big Data in healthcare?",
    "Explain how blockchain works.",
    "What are the ethical challenges associated with artificial intelligence?",
]


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    rows = []

    with httpx.Client(timeout=240) as client:
        for query in QUERIES:
            print(f"Running baseline: {query}")
            baseline = client.post(
                f"{BASE_URL}/api/baseline",
                json={"query": query},
            )
            baseline.raise_for_status()
            baseline_data = baseline.json()

            print(f"Running swarm: {query}")
            started = time.perf_counter()
            swarm = client.post(
                f"{BASE_URL}/api/query",
                json={"query": query},
            )
            swarm.raise_for_status()
            swarm_data = swarm.json()
            swarm_wall_time = time.perf_counter() - started

            rows.append(
                {
                    "query": query,
                    "method": "single_llm_baseline",
                    "score": "",
                    "processing_time": baseline_data["processing_time"],
                    "consensus_score": "",
                }
            )

            rows.append(
                {
                    "query": query,
                    "method": "cooperative_swarm",
                    "score": swarm_data["consensus"]["score"],
                    "processing_time": swarm_wall_time,
                    "consensus_score": swarm_data["consensus"]["score"],
                }
            )

        # A separate score column for the baseline is intentionally left blank:
        # the baseline has no verifier-generated quality score. This prevents
        # inventing an evaluation metric. Run labelled human evaluation or an
        # external evaluator if a direct quality comparison is required.

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "query",
                "method",
                "score",
                "processing_time",
                "consensus_score",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved results to: {OUTPUT}")


if __name__ == "__main__":
    main()
