# Cleaning Report: Campus Café Orders

## 1. The data set

`orders_messy.csv` is an order export from a campus café with two branches, North and South. It has 17 raw rows and six columns:

| Column | Meaning |
|---|---|
| `order_id` | Order number |
| `channel` | How the order was placed: app, web or walk-in |
| `ordered` | Order date |
| `wait` | Time until the order was ready |
| `price` | Order price |
| `refunds` | Number of refunds on the order |

The raw file:

```csv
order_id,channel,ordered,wait,price,refunds
North[edit],,,,,
0001,App,03/04/2026,12 min,45 TL,
0001,App,03/04/2026,12 min,45 TL,
0002, app ,03/04/2026,90 s,₺38,1
0003,WEB,04/04/2026,—,"40,50",
0004,Walk in,31/04/2026,8 min,52 TL,
,App,05/04/2026,10 min,30 TL,
0005,walk-in,05/04/2026,0.25 h,41 TL,
0003,WEB,04/04/2026,25 min,"40,50",
South[edit],,,,,
0006,Web ,06/04/2026,3 ticks,39 TL,
0007,APP,06/04/2026,180 min,47 TL,
0008,App,07/04/2026,N/A,-40 TL,
0009,walk-in,07/04/2026,15 min,36 TL,2
0010,web,2026-04-08,6 min,44 TL,
0011,App,08/04/2026,11 min,₺43,
0012, Walk-In ,09/04/2026,9 min,40 TL,
```

## 2. How we approached the cleaning

- **Every row is accounted for.** No row disappears silently. Each one is kept, removed for a stated reason, or moved to a quarantine table.
- **Flag, don't delete.** Suspicious values (an impossible date, an unknown unit, an outlier) keep their row, and a `review` column says what needs checking.
- **Missing is not zero.** A blank is filled with 0 only when blank really means "none".
- **No guessing.** A value that can't be converted with confidence stays missing.
- **Library functions, not loops.** Every step uses pandas vectorized functions.

## 3. Cleaning steps

For each step: the problem, what it caused, and how we fixed it.

### Step 1: Read IDs as text and recognise missing markers
- **Problem:** IDs have leading zeros (`0001`). Missing values are written as `—`, `N/A` or left blank.
- **Caused:** Read as numbers, `0001` becomes `1`. `—` is treated as a real value.
- **Fix:**
  ```python
  raw = pd.read_csv(RAW, dtype=str, keep_default_na=False, na_values=["", "—", "N/A"])
  ```

### Step 2: Turn branch headings into a column
- **Problem:** The rows `North[edit]` and `South[edit]` are section headings sitting in the ID column.
- **Caused:** Two fake "orders", and no column that says which branch an order belongs to.
- **Fix:** Mark the heading rows, copy the branch name down with `ffill`, then drop the heading rows.
  ```python
  is_head = raw["order_id"].str.endswith("[edit]", na=False)
  raw["branch"] = raw["order_id"].where(is_head).str.removesuffix("[edit]").ffill()
  df = raw.loc[~is_head].copy()
  ```

### Step 3: Remove exact duplicate rows
- **Problem:** Order 0001 appears twice, identical in every field.
- **Caused:** The order is counted twice, and totals and averages are wrong.
- **Fix:** `duplicated()` marks later copies of the same complete row, and we keep the first.
  ```python
  replay = df.duplicated()
  df = df.loc[~replay].copy()
  ```

### Step 4: Quarantine rows with no ID
- **Problem:** One row has no `order_id`.
- **Caused:** The row can't be counted as an order or linked to anything.
- **Fix:** Move it to a `quarantine` table with a reason, instead of deleting it.
  ```python
  no_id = df["order_id"].isna()
  quarantine = df.loc[no_id].assign(reason="missing order_id")
  df = df.loc[~no_id].copy()
  ```

### Step 5: One ID with two different rows
- **Problem:** Order 0003 appears twice. The first row has no wait time (`—`), and the later row says `25 min`.
- **Caused:** Two versions of the same order. This isn't an exact duplicate, so step 3 doesn't catch it.
- **Fix:** The export is in time order, so the last row is the correction. We keep it, then sort by ID so the orders stay in order. (Confirm this rule with whoever owns the data source.)
  ```python
  df = df.drop_duplicates("order_id", keep="last").copy()
  df = df.sort_values("order_id", ignore_index=True)
  ```

### Step 6: Normalise channel spelling
- **Problem:** The channel is written 9 ways: `App`, ` app `, `APP`, `WEB`, `Web `, `web`, `Walk in`, `walk-in`, ` Walk-In `.
- **Caused:** Grouping by channel splits one channel into several groups, so the charts are wrong.
- **Fix:** Strip spaces, normalise case, and replace inner spaces with `-`. That leaves 3 channels: `app`, `web` and `walk-in`.
  ```python
  df["channel"] = (df["channel"].str.strip().str.casefold()
                   .str.replace(r"[\s_]+", "-", regex=True))
  ```

### Step 7: Parse dates
- **Problem:** Two date formats (`03/04/2026` and `2026-04-08`), plus an impossible date, `31/04/2026` (April has 30 days).
- **Caused:** Wrong or failed dates. Mixing day/month order could silently swap days and months.
- **Fix:** Parse each format explicitly and combine the results. The impossible date becomes `NaT`, and its row is flagged and kept.
  ```python
  dmy = pd.to_datetime(df["ordered"], format="%d/%m/%Y", errors="coerce")
  iso = pd.to_datetime(df["ordered"], format="%Y-%m-%d", errors="coerce")
  df["day"] = dmy.fillna(iso)
  df.loc[df["day"].isna(), "review"] += "impossible date; "
  ```

### Step 8: Convert wait times to minutes
- **Problem:** Waits are written in `min`, `s`, `h` and `ticks`.
- **Caused:** The values can't be compared or averaged.
- **Fix:** Extract the number and the unit, then multiply by a conversion factor. `ticks` has no known factor, so it stays missing and is flagged.
  ```python
  parts = df["wait"].str.extract(r"^\s*([\d.]+)\s*([a-z]+)\s*$")
  factor = parts[1].map({"min": 1, "s": 1 / 60, "h": 60})
  df["wait_min"] = pd.to_numeric(parts[0]) * factor
  ```

### Step 9: Keep missing waits as missing
- **Problem:** Two orders have no measured wait time.
- **Caused:** Filling them with 0 would claim those orders were ready instantly. The average would drop from 28.25 to 23.54 minutes.
- **Fix:** Leave them as `NaN`. Pandas skips missing values in `mean()` and `median()`.

### Step 10: Flag outliers
- **Problem:** Order 0007 has a wait of 180 minutes.
- **Caused:** It pulls the average wait (28.25 min) far above the median (11.5 min).
- **Fix:** Flag it, keep it, and report the median as the typical wait. It may be a real delay.
  ```python
  df.loc[df["wait_min"].gt(60), "review"] += "wait > 60 min, check; "
  ```

### Step 11: Clean prices
- **Problem:** Prices are written as `45 TL`, `₺38` and `40,50` (comma as the decimal point), and one is `-40 TL`.
- **Caused:** Prices are text, not numbers, and a negative price is impossible.
- **Fix:** Remove the currency symbols, change `,` to `.`, and convert to numbers. The negative price becomes missing and is flagged.
  ```python
  num = (df["price"].str.replace(r"[^\d,.\-]", "", regex=True)
         .str.replace(",", ".", regex=False))
  df["price_tl"] = pd.to_numeric(num, errors="coerce")
  ```

### Step 12: Fill missing refund counts with 0
- **Problem:** Most refund cells are blank.
- **Caused:** Refund totals would look unknown.
- **Fix:** In this export a blank refund means no refund was issued, so 0 is correct here. This is the opposite choice from step 9, where blank means "not measured".
  ```python
  df["refunds"] = pd.to_numeric(df["refunds"]).fillna(0).astype(int)
  ```

### Step 13: Final checks
- **Problem:** Rows could be lost or duplicated without anyone noticing.
- **Caused:** Silent data loss gives wrong counts.
- **Fix:** Check that every raw row is accounted for, and that each order appears exactly once.
  ```python
  assert kept + removed + replaced == len(raw)   # 17 = 12 + 4 + 1
  assert df["order_id"].is_unique
  ```

## 4. Cleaned result

All 17 raw rows are accounted for:
- **Kept:** 12 orders.
- **Removed:** 4 rows (2 headings, 1 exact duplicate, 1 row with no ID).
- **Replaced:** 1 old version of order 0003.

| order_id | branch | channel | day | wait_min | price_tl | refunds | review |
|---|---|---|---|---|---|---|---|
| 0001 | North | app | 2026-04-03 | 12.0 | 45.0 | 0 | |
| 0002 | North | app | 2026-04-03 | 1.5 | 38.0 | 1 | |
| 0003 | North | web | 2026-04-04 | 25.0 | 40.5 | 0 | |
| 0004 | North | walk-in | | 8.0 | 52.0 | 0 | impossible date |
| 0005 | North | walk-in | 2026-04-05 | 15.0 | 41.0 | 0 | |
| 0006 | South | web | 2026-04-06 | | 39.0 | 0 | unknown unit |
| 0007 | South | app | 2026-04-06 | 180.0 | 47.0 | 0 | wait > 60 min, check |
| 0008 | South | app | 2026-04-07 | | | 0 | negative price |
| 0009 | South | walk-in | 2026-04-07 | 15.0 | 36.0 | 2 | |
| 0010 | South | web | 2026-04-08 | 6.0 | 44.0 | 0 | |
| 0011 | South | app | 2026-04-08 | 11.0 | 43.0 | 0 | |
| 0012 | South | walk-in | 2026-04-09 | 9.0 | 40.0 | 0 | |

Quarantine table (1 row):

| order_id | channel | ordered | wait | price | branch | reason |
|---|---|---|---|---|---|---|
| | App | 05/04/2026 | 10 min | 30 TL | North | missing order_id |

## 5. Output files

- `orders.db` is a SQLite database with two tables: `orders` (12 clean rows) and `quarantine` (1 row).
- `orders_clean.parquet` holds the same clean table in Parquet format. A separate script can load only the columns it needs:
  ```python
  pd.read_parquet("orders_clean.parquet", columns=["order_id", "channel", "wait_min"])
  ```

To run the pipeline:

```bash
pip install pandas pyarrow
python clean.py
```
