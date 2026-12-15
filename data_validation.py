"""
Data Validation Utility
COE203 - Project 4: Campus Cafe Orders Data Analysis

Validates the cleaned Parquet dataset and compares its record count
with the SQLite orders table. This script does not modify project data.
"""

from pathlib import Path
import sqlite3
import sys

import pandas as pd

PARQUET_FILE = Path("orders_clean.parquet")
DATABASE_FILE = Path("orders.db")

REQUIRED_COLUMNS = {
    "order_id", "branch", "channel", "wait_min", "price_tl", "refunds"
}


def validate_parquet():
    if not PARQUET_FILE.exists():
        raise FileNotFoundError(
            f"Missing {PARQUET_FILE}. Run clean.py before validation."
        )

    df = pd.read_parquet(PARQUET_FILE)

    missing_columns = REQUIRED_COLUMNS - set(df.columns)
    if missing_columns:
        raise ValueError(
            "Missing required columns: " + ", ".join(sorted(missing_columns))
        )

    checks = {
        "Dataset is not empty": not df.empty,
        "Order IDs are present": df["order_id"].notna().all(),
        "Order IDs are unique": not df["order_id"].duplicated().any(),
        "Branch values are present": df["branch"].notna().all(),
        "Channel values are present": df["channel"].notna().all(),
        "Waiting times are non-negative when present":
            df["wait_min"].dropna().ge(0).all(),
        "Prices are non-negative when present":
            df["price_tl"].dropna().ge(0).all(),
        "Refund values are non-negative when present":
            df["refunds"].dropna().ge(0).all(),
    }

    print("\n========== DATA VALIDATION REPORT ==========")
    print(f"Parquet file: {PARQUET_FILE}")
    print(f"Number of records: {len(df)}")
    print(f"Columns: {', '.join(df.columns.astype(str))}")
    print("\nValidation checks:")

    for description, passed in checks.items():
        print(f"[{'PASS' if passed else 'FAIL'}] {description}")

    return df, all(checks.values())


def validate_database(parquet_count):
    if not DATABASE_FILE.exists():
        print(f"\n[FAIL] Missing database file: {DATABASE_FILE}")
        return False

    try:
        with sqlite3.connect(DATABASE_FILE) as connection:
            result = pd.read_sql_query(
                "SELECT COUNT(*) AS record_count FROM orders", connection
            )
        database_count = int(result.loc[0, "record_count"])
    except (sqlite3.Error, pd.errors.DatabaseError) as error:
        print(f"\n[FAIL] Could not read SQLite orders table: {error}")
        return False

    passed = database_count == parquet_count
    print("\n========== DATABASE CHECK ==========")
    print(f"SQLite orders records: {database_count}")
    print(f"Parquet records: {parquet_count}")
    print(
        f"[{'PASS' if passed else 'FAIL'}] "
        "SQLite and Parquet record counts match"
    )
    return passed


def main():
    try:
        df, parquet_passed = validate_parquet()
        database_passed = validate_database(len(df))
    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"\nValidation could not be completed: {error}")
        sys.exit(1)

    print("\n========== FINAL RESULT ==========")
    if parquet_passed and database_passed:
        print("All validation checks passed.")
        sys.exit(0)

    print("One or more validation checks failed. Review the report above.")
    sys.exit(1)


if __name__ == "__main__":
    main()
