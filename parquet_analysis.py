import pandas as pd

# Read only selected columns from Parquet
df = pd.read_parquet(
    "orders_clean.parquet",
    columns=["order_id", "branch", "channel", "price_tl"]
)

# Select only orders with prices above 40 TL
selected_orders = df[df["price_tl"] > 40]

print("========== SELECTED PARQUET DATA ==========")
print(selected_orders)

print("\n========== SELECTED COLUMNS ==========")
print(selected_orders[["order_id", "price_tl"]])

print("\nTotal selected orders:", len(selected_orders))