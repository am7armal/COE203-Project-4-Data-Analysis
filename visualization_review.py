"""
Visualization Review Utility
COE203 - Project 4: Campus Cafe Orders Data Analysis

Reviews the generated chart files and prints the grouped values used
to interpret the visualizations. Run visualizations.py before this script.
"""

from pathlib import Path
import sys

import pandas as pd


DATA_FILE = Path("orders_clean.parquet")
CHARTS_DIR = Path("charts")

EXPECTED_CHARTS = [
    "sales_by_branch.png",
    "orders_by_channel.png",
    "average_waiting_time.png",
    "price_distribution.png",
]


def check_chart_files():
    print("\n========== CHART FILE CHECK ==========")
    all_present = True

    for filename in EXPECTED_CHARTS:
        chart_path = CHARTS_DIR / filename
        exists = chart_path.is_file()
        non_empty = exists and chart_path.stat().st_size > 0
        passed = exists and non_empty

        print(
            f"[{'PASS' if passed else 'FAIL'}] {filename}"
            + (f" ({chart_path.stat().st_size} bytes)" if exists else "")
        )
        all_present = all_present and passed

    return all_present


def print_visualization_summaries():
    if not DATA_FILE.is_file():
        raise FileNotFoundError(
            f"Missing {DATA_FILE}. Run clean.py before this script."
        )

    df = pd.read_parquet(DATA_FILE)

    required = {"branch", "channel", "price_tl", "wait_min"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(sorted(missing))
        )

    print("\n========== VALUES BEHIND THE CHARTS ==========")

    print("\nSales by branch (TL):")
    print(df.groupby("branch")["price_tl"].sum().round(2))

    print("\nOrders by channel:")
    print(df.groupby("channel")["channel"].count())

    print("\nAverage waiting time by branch (minutes):")
    print(df.groupby("branch")["wait_min"].mean().round(2))

    print("\nOrder price summary (TL):")
    print(df["price_tl"].describe().round(2))


def main():
    try:
        print_visualization_summaries()
    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"\nReview could not be completed: {error}")
        sys.exit(1)

    charts_passed = check_chart_files()

    print("\n========== FINAL RESULT ==========")
    if charts_passed:
        print("All expected chart files are present and non-empty.")
        sys.exit(0)

    print("Some chart files are missing or empty. Run visualizations.py again.")
    sys.exit(1)


if __name__ == "__main__":
    main()
