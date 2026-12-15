import pandas as pd
import matplotlib.pyplot as plt
import sqlite3


# Load cleaned data from Parquet
df = pd.read_parquet("orders_clean.parquet")

# Basic information
print("\n========== DATASET OVERVIEW ==========")
print("Total orders:", len(df))
print("\nColumns:")
print(df.columns.tolist())

# Statistical summary
print("\n========== STATISTICAL SUMMARY ==========")
print(df[["wait_min", "price_tl", "refunds"]].describe())

# Orders by branch
print("\n========== ORDERS BY BRANCH ==========")
print(df.groupby("branch")["order_id"].count())

# Sales by branch
print("\n========== SALES BY BRANCH ==========")
print(df.groupby("branch")["price_tl"].sum())

# Orders by channel
print("\n========== ORDERS BY CHANNEL ==========")
print(df.groupby("channel")["order_id"].count())

# Average waiting time by branch
print("\n========== AVERAGE WAITING TIME ==========")
print(df.groupby("branch")["wait_min"].mean())

# Total refunds
print("\n========== TOTAL REFUNDS ==========")
print(df["refunds"].sum())