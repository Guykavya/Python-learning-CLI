## Approach

Run, read, divide, explain. The script does the timing; your work is the interpretation. For every gap compute a ratio from your own numbers and attach one reason that comes from how the data is laid out or how the engine works, not from "Polars is Rust" alone.

## What the script does

1. Builds a seeded table (same numbers each time, so a second run is comparable).
2. Writes it once as CSV and once as Parquet, **before** timing starts.
3. Times each read with the best of three runs (the minimum is the run least disturbed by other programs).
4. Calls `collect()` inside the lazy queries so that the work really happens inside the timer.

## Complexity

Every operation is linear in the number of rows; what differs is the constant: text parsing, the number of cores used and the number of bytes read.

## Another way

For serious benchmarks use `timeit` or `pytest-benchmark`, many repeats, a fixed number of threads, and report the spread, not only the best time. Never copy someone else's numbers into your notes: your hardware is not theirs.
