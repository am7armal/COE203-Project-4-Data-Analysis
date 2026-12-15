"""Project 4 - cleaning pipeline: messy CSV -> cleaned table -> SQLite (+ Parquet bonus).

Every step uses pandas vectorized functions (no for loops).
Run:  python clean.py
"""
import sqlite3

import pandas as pd

RAW = "orders_messy.csv"


def step(n, title):
    print(f"\n--- Step {n}: {title}")


# Step 1: read IDs as text and recognise every "missing" marker
step(1, "read the file")
raw = pd.read_csv(RAW, dtype=str, keep_default_na=False, na_values=["", "—", "N/A"])
print(len(raw), "raw rows | first ID:", raw.loc[1, "order_id"])

# Step 2: heading rows ("North[edit]") are data for the rows below them
step(2, "turn branch headings into a column")
is_head = raw["order_id"].str.endswith("[edit]", na=False)
raw["branch"] = raw["order_id"].where(is_head).str.removesuffix("[edit]").ffill()
df = raw.loc[~is_head].copy()
print("headings removed:", int(is_head.sum()), "| rows left:", len(df))

# Step 3: exact replays (identical in every field)
step(3, "remove exact duplicate rows")
replay = df.duplicated()
df = df.loc[~replay].copy()
print("replays removed:", int(replay.sum()))

# Step 4: rows with no order ID cannot be counted as an order -> quarantine
step(4, "quarantine rows with no ID")
no_id = df["order_id"].isna()
quarantine = df.loc[no_id].assign(reason="missing order_id")
df = df.loc[~no_id].copy()
print("quarantined:", len(quarantine))

# Step 5: same ID, different values -> a revision. Rule: the export is in time
# order, so the LAST row is the correction (confirm this rule with the source!)
step(5, "resolve one ID with two different rows")
clash = df["order_id"].duplicated(keep=False)
print(df.loc[clash, ["order_id", "wait"]].to_string(index=False))
n_before = len(df)
df = df.drop_duplicates("order_id", keep="last").copy()
df = df.sort_values("order_id", ignore_index=True)  # back to ID order
replaced = n_before - len(df)
assert df["order_id"].is_unique

# Step 6: spelling variants of the same channel
step(6, "normalise channel spelling")
before = df["channel"].nunique()
df["channel"] = (df["channel"].str.strip().str.casefold()
                 .str.replace(r"[\s_]+", "-", regex=True))
print(f"{before} spellings -> {df['channel'].nunique()} channels:",
      sorted(df["channel"].unique()))

df["review"] = ""  # collects reasons; the row is kept but marked

# Step 7: two date formats + an impossible date
step(7, "parse dates")
dmy = pd.to_datetime(df["ordered"], format="%d/%m/%Y", errors="coerce")
iso = pd.to_datetime(df["ordered"], format="%Y-%m-%d", errors="coerce")
df["day"] = dmy.fillna(iso)
bad_date = df["day"].isna()
df.loc[bad_date, "review"] += "impossible date; "
print("bad dates:", df.loc[bad_date, "ordered"].tolist())

# Step 8: wait times in mixed units -> minutes; unknown unit stays missing
step(8, "convert wait to minutes")
parts = df["wait"].str.extract(r"^\s*([\d.]+)\s*([a-z]+)\s*$")
factor = parts[1].map({"min": 1, "s": 1 / 60, "h": 60})
df["wait_min"] = pd.to_numeric(parts[0]) * factor
unknown = df["wait"].notna() & df["wait_min"].isna()
df.loc[unknown, "review"] += "unknown unit; "
print("no conversion factor:", df.loc[unknown, "wait"].tolist())

# Step 9: missing waits stay missing (NOT zero)
step(9, "keep missing waits as missing")
w = df["wait_min"]
print(f"measured {w.count()} of {len(w)} | mean = {w.mean():.2f} min"
      f" | if we wrongly fill 0: {w.fillna(0).mean():.2f} min")

# Step 10: very long waits -> flag, do not delete (could be real)
step(10, "flag outliers")
slow = w.gt(60)
df.loc[slow, "review"] += "wait > 60 min, check; "
print("flagged:", df.loc[slow, ["order_id", "wait_min"]].values.tolist(),
      f"| median = {w.median():.2f} min")

# Step 11: prices like "45 TL", "₺38", "40,50" -> one float column
step(11, "clean prices")
num = (df["price"].str.replace(r"[^\d,.\-]", "", regex=True)
       .str.replace(",", ".", regex=False))
df["price_tl"] = pd.to_numeric(num, errors="coerce")
neg = df["price_tl"].lt(0)
df.loc[neg, "review"] += "negative price; "
df.loc[neg, "price_tl"] = pd.NA
print("negative prices removed:", int(neg.sum()))

# Step 12: refunds blank = none issued (the system leaves it empty) -> 0
step(12, "fill missing refund counts with 0")
df["refunds"] = pd.to_numeric(df["refunds"]).fillna(0).astype(int)
print("refunds:", df["refunds"].tolist())

# Step 13: checks - every raw row is accounted for
step(13, "final checks")
kept, removed = len(df), int(is_head.sum() + replay.sum()) + len(quarantine)
assert kept + removed + replaced == len(raw), "rows do not reconcile"
assert df["order_id"].is_unique
print(f"{len(raw)} raw rows = {kept} kept + {removed} removed + {replaced} old revision")

# Save: database + Parquet (bonus)
clean = df[["order_id", "branch", "channel", "day", "wait_min",
            "price_tl", "refunds", "review"]]
with sqlite3.connect("orders.db") as conn:
    clean.to_sql("orders", conn, if_exists="replace", index=False)
    quarantine.to_sql("quarantine", conn, if_exists="replace", index=False)
clean.to_parquet("orders_clean.parquet", index=False)
print("\nSaved orders.db and orders_clean.parquet\n")
print(clean.to_string(index=False))
