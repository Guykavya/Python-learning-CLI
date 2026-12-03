# Problem plan: da.14 Polars and Parquet (20 problems)

Status: PLAN (2026-12-03). Chapter not written. **Kavya's priority chapter for version 2.** Function style. Ids `da.14.p001` … `p020`.

Rules: [README.md](README.md) (R1–R5) and [problem-writing-library-tracks.md](../guides/problem-writing-library-tracks.md).
- Polars (2.1.0 here) and pyarrow are already in `pyproject.toml` (`polars>=1.0`, `pyarrow>=17`) and DuckDB is there for p017. Tests build small frames in memory and write Parquet to `tmp_path`. No network, no big files.
- Polars output formatting and plan text change between versions: tests compare **values** (`to_dicts()`, `to_dict(as_series=False)`, `polars.testing.assert_frame_equal` with `check_row_order=False` where order is not the point), never printed tables or `explain()` text.
- Accept column order differences only where the statement says so. Seeds fixed. Hand-trace the p004 trace.
- Already covered in da.04: one topic ("introduction to Polars") and problem p054 "The same question in Polars". Do not repeat that; start from there and go deep. Parquet basics also appear in shared.02 (pyarrow) and da.07 (DuckDB over Parquet); link, do not repeat.
- `assessment`: p004 trace, p009 fix, p016 explain, p019 build. The LAB (p020) has none and uses only numbers the learner measures on their own machine.
- Real output in the chapter only (Polars and uv run for real); install line `uv add polars pyarrow`.

Chapter outline: 1 Why Polars: columnar, Rust, all cores, lazy · 2 Install with uv, first DataFrame · 3 Expressions: select, with_columns, filter · 4 group_by, aggregations, window functions (`over`) · 5 Joins · 6 Null vs NaN, strings and dates · 7 The lazy API: scan, query plan, collect, pushdown · 8 Parquet: columnar layout, row groups, compression, schema, types · 9 Reading and writing, partitioned (hive) datasets · 10 DuckDB, pyarrow and pandas next to Polars · 11 Common traps · 12 Project: a typed partitioned dataset · Summary, Checklist, Further reading.

| # | Title | Tier | Kind | Idea / what the tests check | Ch. |
|---|---|---|---|---|---|
| 1 | Add a total column ✅ | drill | code | `add_total(df)` with an expression: `price * qty` as `total`; original columns kept, input not mutated. | 3 |
| 2 | Filter with expressions ✅ | drill | code | `big_orders(df, min_total, countries)` with `&`, `is_in`; nulls in `total` are dropped. | 3 |
| 3 | Null is not NaN ✅ | drill | code | `null_report(df)` returns counts of nulls per column and separately NaN counts for float columns. | 6 |
| 4 | Trace: an expression chain ✅ | drill | trace | Predict the printed result of a short `with_columns` / `filter` chain with a null; exact output verified by running. | 3, 6 |
| 5 | Revenue by country ✅ | drill | code | `revenue_by_country(df)` with `group_by().agg()`, sorted by revenue descending then country. | 4 |
| 6 | Rank inside each group ✅ | applied | code | `rank_in_group(df)` with `.over("country")`; ties handled as stated; row count unchanged. | 4 |
| 7 | Four kinds of join ✅ | applied | code | `join_counts(orders, users)` returns row counts for inner, left, anti, semi joins; tests include unmatched rows on both sides. | 5 |
| 8 | Dates and weekly counts ✅ | applied | code | `weekly_counts(df)` parses a string column to dates, truncates to week, counts; handles bad dates as null. | 6 |
| 9 | Fix: fill and flag ✅ | applied | fix | Buggy `fill_and_flag` (fills before flagging, compares to `None` with `==`, wrong dtype for the flag); learner fixes three bugs. | 6 |
| 10 | Parquet round trip ✅ | applied | code | `roundtrip(df, path)` writes and reads back; dtypes (Date, Int64, String, Float64) and nulls survive. | 8 |
| 11 | Read the schema without the data ✅ | applied | code | `parquet_schema(path)` returns `{column: type}` via `pyarrow.parquet.read_schema`; tests check no rows are read (a corrupted row group is tolerated only if the statement says so). | 8 |
| 12 | Read only some columns ✅ | applied | code | `read_columns(path, columns)` returns just those columns in the order asked; unknown column raises `ColumnNotFoundError` surfaced as `ValueError` with the name. | 8-9 |
| 13 | Row group statistics ✅ | deep | code | `row_group_info(path)` returns per row group `(rows, min, max)` of a column using pyarrow metadata; tests write with `row_group_size`. | 8 |
| 14 | A partitioned dataset ✅ | deep | code | `write_partitioned(df, root, column)` creates hive folders `col=value/`; read back with a filter returns only those rows; tests check folder names. | 9 |
| 15 | Build a lazy query ✅ | deep | code | `build_query(path)` returns a `LazyFrame` (no data read yet); `run_query` collects; result equals the eager version. | 7 |
| 16 | Explain: why Parquet, and when CSV ✅ | deep | explain | Columnar layout, compression, types, column pruning versus readability and tiny files; rubric block at the end of `answer.md`. | 8 |
| 17 | SQL over a Parquet file ✅ | deep | code | `sql_totals(path)` runs a DuckDB query on the file and returns a Polars frame equal to the Polars expression result. | 10 |
| 18 | pandas and back ✅ | deep | code | `via_pandas(df)` converts to pandas and back; tests document which dtypes and nulls change (nulls become NaN in some types) and check the stated rule. | 10 |
| 19 | Project: a typed, partitioned dataset ✅ | challenge | build | `build_dataset(csv_text, out_dir)` cleans a messy CSV (types, nulls, dates, duplicates), writes partitioned Parquet; `summary(out_dir)` answers a lazy query; tests check schema, row counts, partitions. | 12 |
| 20 | LAB: measure it yourself ✅ | deep | LAB | Generate data with a seed, time CSV versus Parquet and pandas versus Polars on your machine; record your own numbers and one reason for each gap. | 1, 7-8 |

Tier mix: drill 5 · applied 7 · deep 7 · challenge 1. Kinds: code 16 (incl. build p019), trace 1, fix 1, explain 1, LAB 1.

Model: Sonnet, medium.
