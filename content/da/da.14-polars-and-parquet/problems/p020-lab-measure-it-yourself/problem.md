# LAB: measure it yourself

**Goal.** Measure, on your own machine, how much faster and smaller Parquet is than CSV and how Polars compares with pandas, then explain each gap with one reason from the chapter.

**Why a lab.** Timings depend on your CPU, disk and library versions, so a test cannot check them and this course does not print "the" numbers. You measure them. (Chapter sections 1, 7 and 8 give the reasons; section 11 warns about timing mistakes.)

## Source

Save this script as `lab.py` in an empty folder of your project (it needs `numpy`, `pandas` and `polars`, already installed in the course environment). It builds one million seeded rows (the same on every run), writes them as CSV and Parquet in a temporary folder, and prints the times (the best of three runs, in seconds) and the file sizes. It is safe: it writes only into a new temporary folder.

```python
"""LAB da.14: time CSV vs Parquet and pandas vs Polars on YOUR machine."""
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd
import polars as pl

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
work = Path(tempfile.mkdtemp(prefix="da14_lab_"))

# 1. seeded data: same numbers on every run
rng = np.random.default_rng(0)
data = pl.DataFrame(
    {
        "order_id": np.arange(N),
        "country": rng.choice(["DE", "FR", "ES", "IT", "NL"], N),
        "price": np.round(rng.uniform(1, 100, N), 2),
        "qty": rng.integers(1, 10, N),
        "day": rng.integers(0, 365, N),
    }
)
csv_path = work / "orders.csv"
pq_path = work / "orders.parquet"
data.write_csv(csv_path)
data.write_parquet(pq_path)


def best_of(fn, repeat=3):
    """Smallest time of `repeat` runs, in seconds (the first run warms the disk cache)."""
    times = []
    for _ in range(repeat):
        start = time.perf_counter()
        fn()
        times.append(time.perf_counter() - start)
    return min(times)


def pandas_query(df):
    df = df.assign(total=df["price"] * df["qty"])
    return df.groupby("country")["total"].sum()


def polars_query(lf):
    return (
        lf.with_columns((pl.col("price") * pl.col("qty")).alias("total"))
        .group_by("country")
        .agg(pl.col("total").sum())
        .collect()
    )


rows = [
    ("file size CSV (MB)", csv_path.stat().st_size / 1e6),
    ("file size Parquet (MB)", pq_path.stat().st_size / 1e6),
    ("pandas  read_csv", best_of(lambda: pd.read_csv(csv_path))),
    ("polars  read_csv", best_of(lambda: pl.read_csv(csv_path))),
    ("polars  read_parquet (all columns)", best_of(lambda: pl.read_parquet(pq_path))),
    ("polars  read_parquet (country, price)", best_of(lambda: pl.read_parquet(pq_path, columns=["country", "price"]))),
    ("pandas  read + groupby (CSV)", best_of(lambda: pandas_query(pd.read_csv(csv_path)))),
    ("polars  scan + groupby (CSV)", best_of(lambda: polars_query(pl.scan_csv(csv_path)))),
    ("polars  scan + groupby (Parquet)", best_of(lambda: polars_query(pl.scan_parquet(pq_path)))),
]
print("rows:", N)
for name, value in rows:
    print(f"{name:40s} {value:10.3f}")
print("files are in", work, "(delete the folder when you are done)")
```

## Task

1. Run `python lab.py` (about a minute). Run it a second time and note how much your numbers move between runs. Write the two runs of the **file size** lines and of the **three read lines** into `answer.md`.
2. Run `python lab.py 200000` and `python lab.py 3000000` as well. Does each gap (CSV vs Parquet size; pandas vs Polars read time) grow, shrink or stay about the same as the number of rows grows?
3. For **each** of these five gaps, write one sentence of the form "X is faster/smaller than Y by about N times because ...", using **your own measured numbers** and a reason from the chapter:
   a. Parquet file size against CSV size;
   b. `polars read_csv` against `pandas read_csv`;
   c. `read_parquet` (all columns) against `polars read_csv`;
   d. `read_parquet` with `columns=["country", "price"]` against all columns;
   e. `scan + groupby` on Parquet against `scan + groupby` on CSV.
4. Name one measurement mistake that would make your numbers misleading (for example a single run, a cold or warm disk cache, or timing the file creation too) and say how the script avoids it or how you could.

## What to write in `answer.md`

- Your machine in one line (CPU cores, RAM, SSD or HDD, operating system, Polars and pandas versions: `python -c "import polars, pandas; print(polars.__version__, pandas.__version__)"`).
- Your table of numbers for step 1 and the answer to step 2.
- The five "because" sentences of step 3 and the measurement mistake of step 4.

The `answer.md` of this problem lists what a good answer contains; it contains no numbers, because yours are the only valid ones.
