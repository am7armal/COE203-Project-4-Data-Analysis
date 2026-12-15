import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Load cleaned data
df = pd.read_parquet("orders_clean.parquet")

# Create charts folder
Path("charts").mkdir(exist_ok=True)

# 1. Sales by branch
sales = df.groupby("branch")["price_tl"].sum()

sales.plot(kind="bar", title="Total Sales by Branch")
plt.ylabel("Sales (TL)")
plt.xlabel("Branch")
plt.tight_layout()
plt.savefig("charts/sales_by_branch.png")
plt.close()

# 2. Orders by channel
orders = df.groupby("channel")["order_id"].count()

orders.plot(kind="bar", title="Orders by Channel")
plt.ylabel("Number of Orders")
plt.xlabel("Channel")
plt.tight_layout()
plt.savefig("charts/orders_by_channel.png")
plt.close()

# 3. Average waiting time by branch
waiting = df.groupby("branch")["wait_min"].mean()

waiting.plot(kind="bar", title="Average Waiting Time by Branch")
plt.ylabel("Waiting Time (Minutes)")
plt.xlabel("Branch")
plt.tight_layout()
plt.savefig("charts/average_waiting_time.png")
plt.close()

# 4. Order price distribution
df["price_tl"].dropna().plot(
    kind="hist",
    bins=6,
    title="Order Price Distribution"
)
plt.xlabel("Price (TL)")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("charts/price_distribution.png")
plt.close()

print("All charts created successfully!")
print("Check the charts folder.")