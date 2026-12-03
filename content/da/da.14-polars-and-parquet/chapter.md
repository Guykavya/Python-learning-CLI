# Chapter 14 (DA): Polars and Parquet

In da.04 you met Polars for one section: the same group-by question asked in pandas and in Polars. That was a taste. This chapter goes deep, in two linked halves.

The **first half is a table library**: Polars. You learn to think in **expressions**, to join and group without an index, to treat `null` and `NaN` as two different things, and to write **lazy queries** that Polars optimises before it runs them.

The **second half is a file format**: Parquet. A Parquet file is not "a CSV that is smaller". It stores each **column** separately, with its type, with statistics, in blocks you can skip. Once you see the layout, you can say *why* a query is fast or slow before you run it, and you know when plain CSV is still the right answer.

By the end of this chapter you reach three outcomes:

- You can **rewrite a pandas analysis as Polars expressions and lazy queries**.
- You can **write and read typed, partitioned Parquet**, and explain when CSV is still right.
- You can **say why a query is fast or slow from the layout of the data**.

Along the way you will answer these questions:

- What is an expression, and why does `pl.col("a") * 2` not compute anything by itself?
- Why does `with_columns` evaluate its expressions side by side, not one after the other?
- What is the difference between `null` and `NaN`, and which one poisons a sum?
- What is the difference between a `semi` join and an `inner` join?
- What does `.lazy()` buy you, and what is "predicate pushdown"?
- What is inside a Parquet file: row groups, column chunks, pages, a footer?
- Why can a filter on a Parquet file skip data without reading it?
- What does a partitioned (hive) dataset look like on disk, and when is it a bad idea?
- How do DuckDB, pyarrow and pandas fit next to Polars?

Prerequisites: da.04 (pandas transformations, including its Polars section), and core.25 (Working with uv) for the install line. We use group-by, joins, dates and missing data as ideas you already know; only the spelling is new.

## How to use this chapter

- Type the code yourself in a script or a notebook. A Polars expression is easy to read and hard to write from memory until your hands know it.
- When you see a **Predict the output** or **Try it** box, decide your answer first. Only then open the hidden answer.
- **Every output below was produced by running the code above it**, in one session from top to bottom, with **Polars 2.1.0** and **pyarrow 26.0.0** on Linux and Python 3.14. Everything is **offline**: the data is built in code with a seeded random generator, and files are written only to a temporary folder.
- **Machine-specific values** are labelled where they appear: timings, file sizes in bytes (they depend on the library version), temporary paths and the text of query plans. Yours will differ a little. The ideas will not.
- Polars is young and changes its words between versions. A method may be renamed, and the **text of a query plan changes often**. The chapter and its problems check **values**, never the layout of a printed table or a plan.
- Older chapters are linked, not repeated: group-by and joins as ideas are in da.04, Parquet through pyarrow is in shared.02, and DuckDB over Parquet is in da.07.

## Table of contents

1. [Why Polars, and why Parquet](#1-why-polars-and-why-parquet)
2. [Install with uv, and your first DataFrame](#2-install-with-uv-and-your-first-dataframe)
3. [Expressions: select, with_columns, filter](#3-expressions-select-with_columns-filter)
4. [group_by, aggregations and window functions](#4-group_by-aggregations-and-window-functions)
5. [Joins](#5-joins)
6. [Null versus NaN, strings and dates](#6-null-versus-nan-strings-and-dates)
7. [The lazy API: scan, plan, collect](#7-the-lazy-api-scan-plan-collect)
8. [Parquet: the layout of the file](#8-parquet-the-layout-of-the-file)
9. [Reading, writing and partitioned datasets](#9-reading-writing-and-partitioned-datasets)
10. [DuckDB, pyarrow and pandas next to Polars](#10-duckdb-pyarrow-and-pandas-next-to-polars)
11. [Common traps](#11-common-traps)
12. [Project: a typed, partitioned dataset from a messy CSV](#12-project-a-typed-partitioned-dataset-from-a-messy-csv)
13. [Summary](#summary)

## 1. Why Polars, and why Parquet

### 1.1 What is different from pandas

You already know the table idea. pandas keeps it in **rows with an index**, runs **one step at a time**, and uses mostly one core. Polars was built later and made different choices:

| | pandas | Polars |
|---|---|---|
| Row labels (index) | yes, central | **none**: rows are positions |
| How you write a step | method calls, `[]`, `loc` | **expressions** inside a few verbs |
| When code runs | eager: every line runs at once | eager **or lazy**: plan first, optimise, run once |
| Threads | mostly one | uses all cores in most operations |
| Missing values | `NaN`, `None`, `pd.NA` | one `null` for every type, `NaN` stays a float value |
| Memory layout | NumPy or Arrow | **Arrow** columns |
| Written in | Python, C, Cython | Rust |

Two of these rows matter most for this chapter. **No index** removes a whole family of bugs (alignment surprises, duplicate labels), but it also means that you ask for things by **column name and position**, never by label. **Lazy execution** is the reason Polars can be much faster than the same steps written eagerly, because it can see the whole question before it reads any data.

Polars is **not** a replacement that you must switch to. pandas is everywhere, and the libraries around it (plotting, scikit-learn, statsmodels) expect it. Polars is the better tool when the table is large, when the same pipeline must run again and again, or when you want the type safety of a column that cannot silently turn into floats. A good analyst knows both and can move a table between them (section 10).

### 1.2 What is different from CSV

CSV is **text, row by row**. Every number is written as characters, every reader must guess the types again, and to read one column you must read all of them.

Parquet is **binary, column by column**:

```text
CSV (row by row)                    Parquet (column by column)
order_id,country,price              order_id : 1  2  3  4  5 ...
1,DE,10.0                           country  : DE DE FR FR FR ...   (stored as a small dictionary)
2,DE,20.0                           price    : 10.0 20.0 null 5.0 ...
3,FR,                               + the type of each column
4,FR,5.0                            + min / max of each block
```

Because a column holds **values of one type**, they compress very well (a column of country codes is mostly repeats). Because the file knows the **type**, nothing is guessed. Because it stores **min and max** per block, a reader can skip blocks that cannot match a filter. Section 8 shows each of these with real files.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw two storage layouts for the same 6-row table with columns order_id, country, price. Left, 'CSV': six horizontal strips, each strip holds the three values of one row. Right, 'Parquet': three vertical strips, one per column, each holding its six values, with the country strip drawn as a small dictionary (DE, FR) plus six small index numbers. Highlight the price strip only, in yellow, and draw a hand reading it: on the left the hand must touch all six strips, on the right it touches one."

## 2. Install with uv, and your first DataFrame

### 2.1 Install

In a uv project (core.25), the install is one line:

```bash
uv add polars pyarrow
```

`polars` is the table library. `pyarrow` is the Arrow and Parquet toolkit that Polars uses for some conversions and that we use in section 8 to **look inside** Parquet files. In this course's environment both are already installed, so you can run the chapter without installing anything. (Output of this command is not shown: it would be a list of versions that PyPI changes every day. The `uv add` output format is in core.25, section 5.)

### 2.2 Setup for the whole chapter

The next block imports what we need and makes printed tables compact. `ASCII_MARKDOWN` is only a **display** setting: it changes how a table looks in text, not what it holds. A temporary folder keeps every file we write.

```python run
import sys, platform, tempfile, pathlib, time
import numpy as np
import polars as pl
import pyarrow as pa
import pyarrow.parquet as pq

pl.Config.set_tbl_formatting("ASCII_MARKDOWN")
pl.Config.set_tbl_rows(10)
pl.Config.set_tbl_cols(10)
pl.Config.set_tbl_width_chars(100)

_tmp = tempfile.TemporaryDirectory()
tmp = pathlib.Path(_tmp.name)

print("python ", sys.version.split()[0])
print("system ", platform.system())
print("polars ", pl.__version__)
print("pyarrow", pa.__version__)
print("temp folder ready:", tmp.exists())
```
```text
python  3.14.4
system  Linux
polars  2.1.0
pyarrow 26.0.0
temp folder ready: True
```

### 2.3 A first DataFrame

A **DataFrame** is a table: a list of named **columns**, each of one type, all the same length. We build a small orders table by hand. It has a few holes on purpose, because real tables do: a missing price, a `NaN`, a missing country, a bad date.

```python run
orders = pl.DataFrame({
    "order_id": [1, 2, 3, 4, 5, 6, 7, 8],
    "country":  ["DE", "DE", "FR", "FR", "FR", "ES", "ES", None],
    "price":    [10.0, 20.0, None, 5.0, float("nan"), 8.0, 12.5, 30.0],
    "qty":      [2, 1, 3, None, 4, 1, 2, 1],
    "ordered":  ["2026-01-05", "2026-01-06", "2026-01-12", "bad",
                 "2026-01-13", "2026-01-20", "2026-01-21", "2026-01-27"],
})
print(orders)
```
```text
shape: (8, 5)
| order_id | country | price | qty  | ordered    |
| ---      | ---     | ---   | ---  | ---        |
| i64      | str     | f64   | i64  | str        |
|----------|---------|-------|------|------------|
| 1        | DE      | 10.0  | 2    | 2026-01-05 |
| 2        | DE      | 20.0  | 1    | 2026-01-06 |
| 3        | FR      | null  | 3    | 2026-01-12 |
| 4        | FR      | 5.0   | null | bad        |
| 5        | FR      | NaN   | 4    | 2026-01-13 |
| 6        | ES      | 8.0   | 1    | 2026-01-20 |
| 7        | ES      | 12.5  | 2    | 2026-01-21 |
| 8        | null    | 30.0  | 1    | 2026-01-27 |
```

Read the table. Under each column name Polars prints its **type**: `i64` (64-bit integer), `str` (string), `f64` (64-bit float). The missing country and the missing price are printed as `null`; the price in row 5 is `NaN`. They look different here because they **are** different (section 6).

Some basics you will use all the time:

```python run
print("shape  :", orders.shape)
print("columns:", orders.columns)
print("schema :", orders.schema)
print("price column is a Series:", type(orders["price"]).__name__, "with", orders["price"].len(), "values")
print("dtype of qty:", orders["qty"].dtype)
```
```text
shape  : (8, 5)
columns: ['order_id', 'country', 'price', 'qty', 'ordered']
schema : Schema({'order_id': Int64, 'country': String, 'price': Float64, 'qty': Int64, 'ordered': String})
price column is a Series: Series with 8 values
dtype of qty: Int64
```

`shape` is `(rows, columns)`. `schema` maps every column name to its dtype. A column pulled out with `orders["price"]` is a **Series**, the one-column building block. Notice that the integer column `qty` stayed an **integer** even though it has a missing value. In pandas that column would have become a float to make room for `NaN`; in Polars a missing value is `null`, which fits in any type.

| Polars dtype | Holds | Example |
|---|---|---|
| `Int64`, `Int32`, `UInt32` ... | whole numbers (the number is the bit width) | `7` |
| `Float64`, `Float32` | decimals | `12.5` |
| `String` | text | `"DE"` |
| `Boolean` | true or false | `True` |
| `Date` | a calendar day | `2026-01-05` |
| `Datetime` | a day and time (with a precision, maybe a time zone) | `2026-01-05 13:45:00` |
| `Categorical` | text with few distinct values, stored as numbers | country codes |
| `List`, `Struct` | a list or a record inside one cell | `[1, 2, 3]` |

> **Predict the output.** What dtype does `pl.Series([1, 2, None])` have? And `pl.Series([1.5, float("nan"), None])`? How many values are `null` in the second one?

<details><summary>Answer</summary>

The first is `Int64`: the `None` becomes a `null` and the type stays integer. The second is `Float64`. It holds **one** `null` (the `None`) and one `NaN` (a real float value), so `null_count()` is `1`, not `2`. You can confirm it in the REPL with `pl.Series([1.5, float("nan"), None]).null_count()`.

</details>

### 2.4 Eager and lazy, in one sentence

What you just did is **eager**: each line runs at once on data in memory. The same verbs also exist in a **lazy** form (section 7) that only records what you want and runs it later. Everything in sections 3 to 6 works the same in both; we use eager because it shows results at once.

## 3. Expressions: select, with_columns, filter

### 3.1 An expression is a recipe

`pl.col("price")` does not read the price column. It is an **expression**: a small object that says "the column named price". `pl.col("price") * 2` is another expression ("that column, times two"). Nothing is computed until you give the expression to a **verb** that has a table to run it on.

```python run
expr = pl.col("price") * pl.col("qty")
print(type(expr).__name__)
print(expr)
print(orders.select(expr.alias("total")))
```
```text
Expr
[(col("price")) * (col("qty"))]
shape: (8, 1)
| total |
| ---   |
| f64   |
|-------|
| 20.0  |
| 20.0  |
| null  |
| null  |
| NaN   |
| 8.0   |
| 25.0  |
| 30.0  |
```

The first two lines show a recipe, not a result. The third hands the recipe to `select`, which runs it on `orders`. `alias("total")` names the result; without it the column would be named after the first column in the expression (`price`).

This split matters. Because the recipe exists **before** the data, Polars can look at all of your recipes together, reorder them, run independent ones on different cores, and skip the parts you never use. That is the whole trick behind its speed.

The four verbs you need first:

| Verb | What it does | Result has |
|---|---|---|
| `select(...)` | pick or compute columns | **only** the columns you list |
| `with_columns(...)` | add or replace columns | **all** old columns, plus the new ones |
| `filter(...)` | keep rows where the expression is true | the same columns, fewer rows |
| `sort(...)` | order the rows | the same rows, reordered |

### 3.2 with_columns and filter

```python run
with_total = orders.with_columns((pl.col("price") * pl.col("qty")).alias("total"))
print(with_total)
print("input unchanged, columns:", orders.columns)
```
```text
shape: (8, 6)
| order_id | country | price | qty  | ordered    | total |
| ---      | ---     | ---   | ---  | ---        | ---   |
| i64      | str     | f64   | i64  | str        | f64   |
|----------|---------|-------|------|------------|-------|
| 1        | DE      | 10.0  | 2    | 2026-01-05 | 20.0  |
| 2        | DE      | 20.0  | 1    | 2026-01-06 | 20.0  |
| 3        | FR      | null  | 3    | 2026-01-12 | null  |
| 4        | FR      | 5.0   | null | bad        | null  |
| 5        | FR      | NaN   | 4    | 2026-01-13 | NaN   |
| 6        | ES      | 8.0   | 1    | 2026-01-20 | 8.0   |
| 7        | ES      | 12.5  | 2    | 2026-01-21 | 25.0  |
| 8        | null    | 30.0  | 1    | 2026-01-27 | 30.0  |
input unchanged, columns: ['order_id', 'country', 'price', 'qty', 'ordered']
```

Look at the `total` column for the rows with holes. Row 3 (`price` is `null`) gives `null`. Row 4 (`qty` is `null`) gives `null`. Row 5 (`price` is `NaN`) gives `NaN`. A missing value **propagates**: if one input is unknown, so is the result. And `orders` itself did not change: Polars verbs return **new** tables, they never edit in place. (There is no `inplace=True`.)

Now filtering. A filter expression returns `True` or `False` per row, and the rows with `True` stay:

```python run
big = orders.filter((pl.col("price") > 9) & (pl.col("qty") >= 2))
print(big)
```
```text
shape: (3, 5)
| order_id | country | price | qty | ordered    |
| ---      | ---     | ---   | --- | ---        |
| i64      | str     | f64   | i64 | str        |
|----------|---------|-------|-----|------------|
| 1        | DE      | 10.0  | 2   | 2026-01-05 |
| 5        | FR      | NaN   | 4   | 2026-01-13 |
| 7        | ES      | 12.5  | 2   | 2026-01-21 |
```

The parentheses are **not optional**. In Python `&` binds tighter than `>`, so without them the expression would read `9 & pl.col("qty")` first and fail. Write each comparison in its own parentheses, joined by `&` (and), `|` (or) and `~` (not). The same rule exists in pandas.

Notice which rows survived: orders 1, 5 and 7. Two surprises are hiding here. Order 3 (`price` is `null`) is **dropped**: `null > 9` is not `True`, it is `null`, and a filter keeps only `True`. But order 5, whose price is `NaN`, **stays**: Polars sorts and compares `NaN` as *larger than every number*, so `NaN > 9` is `True`. A missing price slipped through your "expensive orders" filter. Section 6 shows how to guard against it.

Some filters you will write every week:

```python run
print("in a set      :", orders.filter(pl.col("country").is_in(["DE", "ES"]))["order_id"].to_list())
print("between       :", orders.filter(pl.col("price").is_between(8, 20))["order_id"].to_list())
print("not null      :", orders.filter(pl.col("country").is_not_null())["order_id"].to_list())
print("string starts :", orders.filter(pl.col("ordered").str.starts_with("2026-01-1"))["order_id"].to_list())
```
```text
in a set      : [1, 2, 6, 7]
between       : [1, 2, 6, 7]
not null      : [1, 2, 3, 4, 5, 6, 7]
string starts : [3, 5]
```

### 3.3 Several expressions at once run side by side

This is the biggest difference from `assign` in pandas. In one `with_columns`, all the expressions see the **original** table. A later one cannot use a column an earlier one just made:

```python run
try:
    orders.with_columns(
        pl.col("price").mul(2).alias("double"),
        (pl.col("double") + 1).alias("double_plus_one"),
    )
except Exception as exc:
    print(type(exc).__name__ + ": " + str(exc).splitlines()[0])

two_steps = (
    orders
    .with_columns(pl.col("price").mul(2).alias("double"))
    .with_columns((pl.col("double") + 1).alias("double_plus_one"))
)
print(two_steps.select("price", "double", "double_plus_one").head(3))
```
```text
ColumnNotFoundError: unable to find column "double"; valid columns: ["order_id", "country", "price", "qty", "ordered"]
shape: (3, 3)
| price | double | double_plus_one |
| ---   | ---    | ---             |
| f64   | f64    | f64             |
|-------|--------|-----------------|
| 10.0  | 20.0   | 21.0            |
| 20.0  | 40.0   | 41.0            |
| null  | null   | null            |
```

The first call fails because, inside the same `with_columns`, there is no column called `double` yet. The fix is to chain a second `with_columns`. In exchange, the expressions inside **one** verb can be computed in parallel, which is why Polars does it this way.

### 3.4 Conditions, constants and many columns

`pl.when(...).then(...).otherwise(...)` is the expression form of if/else. `pl.lit(...)` is a constant:

```python run
sized = orders.with_columns(
    pl.when(pl.col("price") >= 20).then(pl.lit("large"))
      .when(pl.col("price") >= 10).then(pl.lit("medium"))
      .otherwise(pl.lit("small"))
      .alias("size")
)
print(sized.select("order_id", "price", "size"))
```
```text
shape: (8, 3)
| order_id | price | size   |
| ---      | ---   | ---    |
| i64      | f64   | str    |
|----------|-------|--------|
| 1        | 10.0  | medium |
| 2        | 20.0  | large  |
| 3        | null  | small  |
| 4        | 5.0   | small  |
| 5        | NaN   | large  |
| 6        | 8.0   | small  |
| 7        | 12.5  | medium |
| 8        | 30.0  | large  |
```

Read row 3 (`price` is `null`) and row 5 (`NaN`). A `when` condition that is `null` counts as "not true", so row 3 falls through to `otherwise` and is labelled `small`. Row 5 is labelled `large`, because `NaN >= 20` is `True` (the same rule as in the filter above). Both labels are **silent wrong answers** for an unknown price, and a good reason to decide on purpose what to do with missing values (section 6).

To apply one expression to many columns, give `pl.col` several names, a pattern or a type:

```python run
print(orders.select(pl.col("price", "qty").fill_null(0)).head(4))
print(orders.select(pl.col(pl.Float64).is_null().sum()))
```
```text
shape: (4, 2)
| price | qty |
| ---   | --- |
| f64   | i64 |
|-------|-----|
| 10.0  | 2   |
| 20.0  | 1   |
| 0.0   | 3   |
| 5.0   | 0   |
shape: (1, 1)
| price |
| ---   |
| u32   |
|-------|
| 1     |
```

The first line fills the nulls in two columns at once. The second applies one test to **every column of one type**. The module `polars.selectors` (usually imported as `cs`) offers more choices: `cs.numeric()`, `cs.string()`, `cs.starts_with("p")`.

> **Predict the output.** Using the `orders` table, what does `orders.filter(pl.col("qty") != 1).height` print? Count the rows by hand first. Remember what a filter does with `null`.

<details><summary>Answer</summary>

`4`. The `qty` column is `[2, 1, 3, null, 4, 1, 2, 1]`. The values different from 1 are `2, 3, 4, 2`: four rows. The `null` row is **not** kept, because `null != 1` is `null`, not `True`. If you answered 5 you counted the `null` row as "not equal to 1". To keep it, write `(pl.col("qty") != 1) | pl.col("qty").is_null()`.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Animate how an expression becomes a result. Left, a table named orders with columns price and qty (8 rows). Middle, a speech bubble containing the recipe `pl.col('price') * pl.col('qty')` with a note 'a recipe, not data'. Right, the same table with a new column total filling in row by row, with the rows where price or qty is null turning grey and showing null. Show an arrow labelled 'select / with_columns' carrying the recipe from the bubble to the table."

## 4. group_by, aggregations and window functions

### 4.1 group_by and agg

The idea is the split-apply-combine of da.04. The spelling: `group_by` takes the key columns, and `agg` takes **expressions** that each reduce a group to one value (no tuples, no `named aggregation`).

```python run
by_country = (
    orders.group_by("country")
    .agg(
        pl.len().alias("orders"),
        pl.col("qty").sum().alias("units"),
        pl.col("price").sum().alias("revenue"),
    )
    .sort("country")
)
print(by_country)
```
```text
shape: (4, 4)
| country | orders | units | revenue |
| ---     | ---    | ---   | ---     |
| str     | u32    | i64   | f64     |
|---------|--------|-------|---------|
| null    | 1      | 1     | 30.0    |
| DE      | 2      | 3     | 30.0    |
| ES      | 2      | 3     | 20.5    |
| FR      | 3      | 7     | NaN     |
```

Three things to read here.

1. `pl.len()` counts the **rows** of each group, nulls included. (`pl.col("qty").count()` counts only the non-null values, a different number.)
2. The row with a missing country became its **own group**, with the key `null`. Polars does not drop it. `sort` put it first.
3. The revenue of `FR` is **`NaN`**. One `NaN` among three prices made the whole sum `NaN`, while the `null` price of order 3 was simply skipped. This is the most important difference between the two kinds of "missing", and section 6 is about it. Do not trust a group total that prints `NaN`.

### 4.2 The order of groups is not promised

A `group_by` returns its groups in **no guaranteed order**, and the order can differ between two runs of the same code (the groups are computed on several threads). Two ways to get a stable result:

- add `.sort(...)` afterwards (almost always the right answer for a report);
- pass `maintain_order=True` to keep the groups in the order they first appear. It costs some speed.

```python run
first_seen = orders.group_by("country", maintain_order=True).agg(pl.len().alias("orders"))
print(first_seen["country"].to_list())
```
```text
['DE', 'FR', 'ES', None]
```

A test or a report that depends on group order without sorting is a bug that shows up once in a while.

### 4.3 Aggregation recipes

Every aggregation is an expression, so you can **filter inside it** and compute many things in one pass. We use a small table without missing values, so that the numbers are easy to check by hand:

```python run
sales = pl.DataFrame({
    "country": ["DE", "DE", "DE", "FR", "FR", "FR", "FR", "ES", "ES"],
    "product": ["a", "b", "c", "a", "b", "c", "d", "a", "b"],
    "revenue": [120, 80, 80, 200, 50, 150, 50, 90, 60],
})
summary = sales.group_by("country").agg(
    pl.col("revenue").sum().alias("total"),
    pl.col("revenue").mean().round(1).alias("average"),
    pl.col("revenue").max().alias("best"),
    pl.col("product").n_unique().alias("products"),
    pl.col("revenue").filter(pl.col("revenue") >= 100).sum().alias("big_sales_total"),
    pl.col("product").sort_by("revenue", descending=True).first().alias("best_product"),
).sort("country")
print(summary)
```
```text
shape: (3, 7)
| country | total | average | best | products | big_sales_total | best_product |
| ---     | ---   | ---     | ---  | ---      | ---             | ---          |
| str     | i64   | f64     | i64  | u32      | i64             | str          |
|---------|-------|---------|------|----------|-----------------|--------------|
| DE      | 280   | 93.3    | 120  | 3        | 120             | a            |
| ES      | 150   | 75.0    | 90   | 2        | 0               | a            |
| FR      | 450   | 112.5   | 200  | 4        | 350             | a            |
```

Check `FR` by hand: revenues `200, 50, 150, 50`, total 450, average 112.5, best 200 (product `a`), four products, and only `200` and `150` are at least 100, so `big_sales_total` is 350. The expression `pl.col("revenue").filter(...)` shrinks the group **before** the sum, a job that needs a separate step in pandas.

### 4.4 Window functions with over

`group_by` **shrinks** a table: nine rows become three. Often you want the group's number **next to every row** instead: each sale's share of its country, its rank in its country. That is a **window function**, and in Polars it is one word: `.over(...)`.

```python run
windowed = sales.with_columns(
    pl.col("revenue").sum().over("country").alias("country_total"),
    (pl.col("revenue") / pl.col("revenue").sum().over("country")).round(3).alias("share"),
    pl.col("revenue").rank("dense", descending=True).over("country").alias("rank"),
)
print(windowed)
print("rows before:", sales.height, " rows after:", windowed.height)
```
```text
shape: (9, 6)
| country | product | revenue | country_total | share | rank |
| ---     | ---     | ---     | ---           | ---   | ---  |
| str     | str     | i64     | i64           | f64   | u32  |
|---------|---------|---------|---------------|-------|------|
| DE      | a       | 120     | 280           | 0.429 | 1    |
| DE      | b       | 80      | 280           | 0.286 | 2    |
| DE      | c       | 80      | 280           | 0.286 | 2    |
| FR      | a       | 200     | 450           | 0.444 | 1    |
| FR      | b       | 50      | 450           | 0.111 | 3    |
| FR      | c       | 150     | 450           | 0.333 | 2    |
| FR      | d       | 50      | 450           | 0.111 | 3    |
| ES      | a       | 90      | 150           | 0.6   | 1    |
| ES      | b       | 60      | 150           | 0.4   | 2    |
rows before: 9  rows after: 9
```

`over("country")` means: compute this expression **inside each country** and give every row of that country its group's answer. The row count does not change. `group_by` is the tool when you want one row per group; `over` is the tool when you want to keep all rows. (It is the same job as `transform` in pandas.)

> **Predict the output.** For `sales`, how many rows come back from `sales.group_by("country").agg(pl.col("revenue").sum())`, and how many from `sales.with_columns(pl.col("revenue").sum().over("country"))`?

<details><summary>Answer</summary>

`3` and `9`. `group_by` keeps one row per country (DE, FR, ES). The `over` form keeps all nine rows and repeats each country's total on its rows.

</details>

### 4.5 Ties: four ways to rank

Look at the `DE` rows: two sales have revenue 80, a **tie**. The `method` you pass to `rank` decides the numbers:

```python run
de = sales.filter(pl.col("country") == "DE")
ranks = de.with_columns(
    pl.col("revenue").rank("min", descending=True).alias("min"),
    pl.col("revenue").rank("dense", descending=True).alias("dense"),
    pl.col("revenue").rank("ordinal", descending=True).alias("ordinal"),
    pl.col("revenue").rank("average", descending=True).alias("average"),
)
print(ranks.drop("country"))
```
```text
shape: (3, 6)
| product | revenue | min | dense | ordinal | average |
| ---     | ---     | --- | ---   | ---     | ---     |
| str     | i64     | u32 | u32   | u32     | f64     |
|---------|---------|-----|-------|---------|---------|
| a       | 120     | 1   | 1     | 1       | 1.0     |
| b       | 80      | 2   | 2     | 2       | 2.5     |
| c       | 80      | 2   | 2     | 3       | 2.5     |
```

| Method | The two tied 80s get | The next rank after them |
|---|---|---|
| `min` | both 2 | 4 (a gap) |
| `dense` | both 2 | 3 (no gap) |
| `ordinal` | 2 and 3 (by row order) | 4 |
| `average` | both 2.5 (a float) | 4 |

(With only three rows, the "next rank" does not exist here; the table describes the rule.) For "top 2 per group" you almost always want `ordinal` (exactly two rows survive) or `dense` (ties both survive). Decide on purpose, and write the choice down.

A running total uses the same window: `pl.col("revenue").cum_sum().over("country")` adds the revenues in **row order** inside each country, so sort first if the order matters.

> **Try it.** Using `sales`, keep only the two best sales of each country. Which expression do you put in `filter`, and how many rows remain?

<details><summary>Answer</summary>

```python
top2 = sales.filter(pl.col("revenue").rank("ordinal", descending=True).over("country") <= 2)
```

`DE` has three rows (keeps 2), `FR` has four (keeps 2), `ES` has two (keeps 2): **6** rows. With `"dense"` instead, the two tied 80s in `DE` would both have rank 2, so `DE` would keep all three rows, and the total would be 7.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw the 9-row sales table on the left, with rows coloured by country (DE blue, FR green, ES orange). In the middle show two arrows. The upper arrow, 'group_by + agg(sum)', leads to a 3-row table (one row per colour). The lower arrow, 'with_columns + over(country)', leads to the same 9-row table with a new column 'country_total' filled in, each row showing its colour's total. Add a third small column 'rank' with the DE rows 1, 2, 2 to show a tie."

## 5. Joins

A join glues two tables on a key. The idea (keys, matching, unmatched rows) is in da.04. We use two small tables built so that **every kind of mismatch is present**:

```python run
buys = pl.DataFrame({
    "order_id": [101, 102, 103, 104, 105],
    "user_id":  [1, 1, 2, 9, None],
    "amount":   [30, 20, 50, 10, 15],
})
users = pl.DataFrame({
    "user_id": [1, 2, 3],
    "name":    ["Asha", "Ben", "Chen"],
})
print(buys)
print(users)
```
```text
shape: (5, 3)
| order_id | user_id | amount |
| ---      | ---     | ---    |
| i64      | i64     | i64    |
|----------|---------|--------|
| 101      | 1       | 30     |
| 102      | 1       | 20     |
| 103      | 2       | 50     |
| 104      | 9       | 10     |
| 105      | null    | 15     |
shape: (3, 2)
| user_id | name |
| ---     | ---  |
| i64     | str  |
|---------|------|
| 1       | Asha |
| 2       | Ben  |
| 3       | Chen |
```

Look for the mismatches before you join: user `9` has orders but is not in `users`; order `105` has **no** user (`null`); user `3` (Chen) has no orders.

### 5.1 The join types

`join(other, on=..., how=...)`. The `how` values are `inner`, `left`, `right`, `full`, `cross`, and two extras that pandas does not have: `semi` and `anti`.

```python run
for how in ["inner", "left", "right", "full", "semi", "anti"]:
    out = buys.join(users, on="user_id", how=how)
    print(f"{how:6s} rows={out.height}  columns={out.columns}")
```
```text
inner  rows=3  columns=['order_id', 'user_id', 'amount', 'name']
left   rows=5  columns=['order_id', 'user_id', 'amount', 'name']
right  rows=4  columns=['order_id', 'amount', 'user_id', 'name']
full   rows=6  columns=['order_id', 'user_id', 'amount', 'user_id_right', 'name']
semi   rows=3  columns=['order_id', 'user_id', 'amount']
anti   rows=2  columns=['order_id', 'user_id', 'amount']
```

| `how` | Keeps | Columns come from |
|---|---|---|
| `inner` | only rows with a match on both sides | both tables |
| `left` | every left row; right columns are `null` when no match | both tables |
| `right` | every right row; left columns are `null` when no match | both tables |
| `full` | every row of both sides | both tables |
| `semi` | the left rows **that have** a match | **left only** |
| `anti` | the left rows that **have no** match | **left only** |

`semi` and `anti` are filters written as joins. They are the clean answer to "which orders belong to a known user?" and "which orders have an unknown user?": no extra columns, and no row is ever **duplicated** even when the right table has several matches.

```python run
print(buys.join(users, on="user_id", how="left"))
print(buys.join(users, on="user_id", how="anti"))
```
```text
shape: (5, 4)
| order_id | user_id | amount | name |
| ---      | ---     | ---    | ---  |
| i64      | i64     | i64    | str  |
|----------|---------|--------|------|
| 101      | 1       | 30     | Asha |
| 102      | 1       | 20     | Asha |
| 103      | 2       | 50     | Ben  |
| 104      | 9       | 10     | null |
| 105      | null    | 15     | null |
shape: (2, 3)
| order_id | user_id | amount |
| ---      | ---     | ---    |
| i64      | i64     | i64    |
|----------|---------|--------|
| 104      | 9       | 10     |
| 105      | null    | 15     |
```

The left join keeps all five orders; orders 104 and 105 have a `null` name. The anti join lists exactly those two. Notice that order **105**, whose `user_id` is `null`, did **not** match anything: in a join, a `null` key never equals another `null`. (Pass `nulls_equal=True` if you really want nulls to match each other; it is rare.)

The `full` join has a detail worth seeing: by default it keeps **both** key columns.

```python run
full = buys.join(users, on="user_id", how="full")
print(full.columns)
full_coalesced = buys.join(users, on="user_id", how="full", coalesce=True)
print(full_coalesced.columns, full_coalesced.height)
```
```text
['order_id', 'user_id', 'amount', 'user_id_right', 'name']
['order_id', 'user_id', 'amount', 'name'] 6
```

`coalesce=True` merges the two key columns into one (the left value, or the right one when the left is missing). Use it when you want a single clean key.

### 5.2 When the key names differ, and when columns collide

```python run
renamed = users.rename({"user_id": "uid"})
print(buys.join(renamed, left_on="user_id", right_on="uid", how="inner").columns)

left = pl.DataFrame({"k": [1, 2], "value": ["a", "b"]})
right = pl.DataFrame({"k": [1, 2], "value": ["x", "y"]})
print(left.join(right, on="k").columns)
print(left.join(right, on="k", suffix="_right").columns)
```
```text
['order_id', 'user_id', 'amount', 'name']
['k', 'value', 'value_right']
['k', 'value', 'value_right']
```

When both tables have a non-key column with the same name, Polars keeps both and adds the **suffix** `_right` to the right one by default. Pass `suffix=` to choose another. There is no `_x` and `_y` as in pandas.

### 5.3 Check the relationship you believe in

The most common join bug is a key that is **not unique** on a side where you thought it was. Every duplicate multiplies rows. Tell Polars what you expect with `validate=`:

```python run
users_dup = pl.DataFrame({"user_id": [1, 1, 2], "name": ["Asha", "Asha (old)", "Ben"]})
for label, right_table in [("unique users", users), ("duplicated user 1", users_dup)]:
    try:
        out = buys.join(right_table, on="user_id", how="left", validate="m:1")
        print(label, "-> ok, rows =", out.height)
    except Exception as exc:
        print(label, "->", type(exc).__name__ + ":", str(exc).splitlines()[0][:110])
print("without validate:", buys.join(users_dup, on="user_id", how="left").height, "rows (was 5)")
```
```text
unique users -> ok, rows = 5
duplicated user 1 -> ComputeError: join keys did not fulfill m:1 validation
without validate: 7 rows (was 5)
```

`"m:1"` means "many left rows to **one** right row". With a unique `users` table it passes. With the duplicated table it raises an error instead of quietly returning more rows. Without `validate`, the same join returned **seven** rows, two more than `buys` has: orders 101 and 102 each matched two user rows, so each appears twice. After every join, make it a habit to compare the row count with what you expect. The other relations are `"1:1"`, `"1:m"` and `"m:m"` (the last asks for nothing).

> **Predict the output.** How many rows does `buys.join(users, on="user_id", how="semi")` return, and what is its list of columns? What if `users` had contained user 1 **twice**?

<details><summary>Answer</summary>

Three rows (orders 101, 102 and 103, the ones whose user exists) and the columns `order_id`, `user_id`, `amount`: **only the left table's columns**. If user 1 appeared twice in `users`, the answer would still be three rows: a semi join only asks "is there a match?", it never repeats a left row. That is why `semi` is safer than `inner` when you only want to filter.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw two small tables, buys (order_id 101-105 with user_id 1, 1, 2, 9, null) and users (user_id 1, 2, 3). Draw a Venn-style picture with the buys keys in the left circle, the users keys in the right circle, and the overlap holding 1 and 2. Put user 9 and the null in the left-only part and user 3 in the right-only part. Then show six small result tables labelled inner, left, right, full, semi, anti, each with the rows it keeps highlighted, and a note that semi and anti show only the left table's columns."

## 6. Null versus NaN, strings and dates

### 6.1 Two kinds of missing

| | `null` | `NaN` |
|---|---|---|
| Meaning | **no value**: unknown, not recorded | a **float value** that is "not a number": `0/0`, a failed calculation |
| Exists in | every dtype | float columns only |
| Test with | `is_null()` | `is_nan()` |
| In `sum` and `mean` | **skipped** | **poisons** the result (the answer is `NaN`) |
| In a comparison or a sort | the result is `null` (not `True`) | `NaN` is treated as bigger than every number |

pandas blurred the two: a missing float was `NaN`. Polars keeps them apart. That is an improvement when you know it, and a source of surprises when you do not. Look at the price column of `orders`, which holds `[10, 20, null, 5, NaN, 8, 12.5, 30]`:

```python run
p = pl.col("price")
print(orders.select(
    p.is_null().sum().alias("nulls"),
    p.is_nan().sum().alias("nans"),
    p.sum().alias("sum"),
    p.mean().alias("mean"),
    p.max().alias("max"),
    p.min().alias("min"),
))
```
```text
shape: (1, 6)
| nulls | nans | sum | mean | max  | min |
| ---   | ---  | --- | ---  | ---  | --- |
| u32   | u32  | f64 | f64  | f64  | f64 |
|-------|------|-----|------|------|-----|
| 1     | 1    | NaN | NaN  | 30.0 | 5.0 |
```

One `null` and one `NaN`. The `sum` and the `mean` are `NaN`: the `null` was skipped but the `NaN` poisoned both. The `max` and the `min` are normal numbers (`30.0` and `5.0`): in this version they quietly skip the `NaN`. So the same column gives a clean answer for one aggregation and a `NaN` for another. If you printed only `min` and `max`, you would think the column was fine.

The cure is to turn `NaN` into a proper `null` once, at the start, so that all of Polars' skip-the-missing rules apply:

```python run
cleaned = orders.with_columns(pl.col("price").fill_nan(None))
p = pl.col("price")
print(cleaned.select(
    p.null_count().alias("nulls"),
    p.sum().alias("sum"),
    p.mean().round(3).alias("mean"),
    p.max().alias("max"),
))
print("null counts per column:", dict(zip(orders.columns, orders.null_count().row(0))))
```
```text
shape: (1, 4)
| nulls | sum  | mean  | max  |
| ---   | ---  | ---   | ---  |
| u32   | f64  | f64   | f64  |
|-------|------|-------|------|
| 2     | 85.5 | 14.25 | 30.0 |
null counts per column: {'order_id': 0, 'country': 1, 'price': 1, 'qty': 1, 'ordered': 0}
```

`fill_nan(None)` replaces `NaN` by `null`. Now there are two nulls, the sum is `85.5` and the mean is the sum divided by the **six** prices that exist. `df.null_count()` gives the null count of every column in one row; it does **not** count `NaN` (that is why the price column showed 1 before).

### 6.2 Do not compare to None

```python run
print("== None   :", orders.select((pl.col("country") == None).sum()).item())
print("is_null() :", orders.select(pl.col("country").is_null().sum()).item())
print("eq_missing:", orders.select(pl.col("country").eq_missing(None).sum()).item())
```
```text
== None   : 0
is_null() : 1
eq_missing: 1
```

`pl.col("country") == None` is `null` for every row (comparing to an unknown gives unknown), so summing it counts nothing. Use `is_null()` to **test**. `eq_missing` is for comparing two columns where "both missing" should count as equal.

### 6.3 Flag first, then fill

When you fill a missing value you **destroy the information** that it was missing. If you might ever need to know which values were real, record that **before** you fill:

```python run
price = pl.col("price")
repaired = orders.with_columns(
    (price.is_null() | price.is_nan()).alias("price_missing"),
    price.fill_nan(None).fill_null(price.fill_nan(None).median()).alias("price_filled"),
).select("order_id", "price", "price_missing", "price_filled")
print(repaired)
```
```text
shape: (8, 4)
| order_id | price | price_missing | price_filled |
| ---      | ---   | ---           | ---          |
| i64      | f64   | bool          | f64          |
|----------|-------|---------------|--------------|
| 1        | 10.0  | false         | 10.0         |
| 2        | 20.0  | false         | 20.0         |
| 3        | null  | true          | 11.25        |
| 4        | 5.0   | false         | 5.0          |
| 5        | NaN   | true          | 11.25        |
| 6        | 8.0   | false         | 8.0          |
| 7        | 12.5  | false         | 12.5         |
| 8        | 30.0  | false         | 30.0         |
```

The median of the six real prices is `11.25`, and it fills rows 3 and 5. The `price_missing` flag shows which ones were guesses. If you fill first and flag afterwards, the flag is always `False`: a very common bug. Filling with a constant (`fill_null(0)`), with a neighbour (`fill_null(strategy="forward")`) or with a group statistic (`median().over("country")`) are all possible. The data decides which one is honest; da.05 is the chapter on that choice.

### 6.4 Strings

String functions live in the `.str` namespace. They work on a whole column at once, and a `null` stays `null`:

```python run
people = pl.DataFrame({
    "name":  ["  Asha K ", "BEN  ", "chen-li", None],
    "email": ["asha@example.com", "ben@school.org", "bad-address", "dev@example.com"],
})
print(people.with_columns(
    pl.col("name").str.strip_chars().str.to_titlecase().alias("clean_name"),
    pl.col("email").str.contains("@").alias("has_at"),
    pl.col("email").str.extract(r"@(.+)$", 1).alias("domain"),
    pl.col("email").str.split("@").list.first().alias("user"),
    pl.col("name").str.len_chars().alias("chars"),
))
```
```text
shape: (4, 7)
| name      | email            | clean_name | has_at | domain      | user        | chars |
| ---       | ---              | ---        | ---    | ---         | ---         | ---   |
| str       | str              | str        | bool   | str         | str         | u32   |
|-----------|------------------|------------|--------|-------------|-------------|-------|
|   Asha K  | asha@example.com | Asha K     | true   | example.com | asha        | 9     |
| BEN       | ben@school.org   | Ben        | true   | school.org  | ben         | 5     |
| chen-li   | bad-address      | Chen-Li    | false  | null        | bad-address | 7     |
| null      | dev@example.com  | null       | true   | example.com | dev         | null  |
```

`str.contains` takes a **regular expression** by default (core.18); pass `literal=True` when you want plain text. `str.extract(pattern, group)` returns one capture group, and `null` when the pattern does not match (the `bad-address` row). `to_titlecase` is `title()` for the column. Because strings are Arrow columns, these functions run in Rust, not in a Python loop, which is the difference from `.apply(lambda ...)`.

### 6.5 Dates

Dates arrive as text. You **parse** them once, then use the `.dt` namespace:

```python run
dated = orders.with_columns(
    pl.col("ordered").str.to_date("%Y-%m-%d", strict=False).alias("day")
)
print(dated.select("ordered", "day").head(5))
print("bad dates became null:", dated["day"].null_count())

try:
    orders.with_columns(pl.col("ordered").str.to_date("%Y-%m-%d"))
except Exception as exc:
    print("strict (default):", type(exc).__name__ + ":", str(exc).splitlines()[0][:100])
```
```text
shape: (5, 2)
| ordered    | day        |
| ---        | ---        |
| str        | date       |
|------------|------------|
| 2026-01-05 | 2026-01-05 |
| 2026-01-06 | 2026-01-06 |
| 2026-01-12 | 2026-01-12 |
| bad        | null       |
| 2026-01-13 | 2026-01-13 |
bad dates became null: 1
strict (default): InvalidOperationError: conversion from `str` to `date` failed in column 'ordered' for 1 out of 8 values: ["bad"]
```

The default is **strict**: one text that does not fit the format stops the whole conversion with an error. `strict=False` turns every bad text into a `null` instead, and you decide what to do with the nulls (count them, report them, drop them). A **format** such as `%Y-%m-%d` is the same code language as `strptime` (core.17).

```python run
d = dated.drop_nulls("day").with_columns(
    pl.col("day").dt.year().alias("year"),
    pl.col("day").dt.month().alias("month"),
    pl.col("day").dt.weekday().alias("weekday"),
    pl.col("day").dt.truncate("1w").alias("week_start"),
    (pl.col("day") - pl.date(2026, 1, 1)).dt.total_days().alias("days_since_jan1"),
)
print(d.select("ordered", "year", "month", "weekday", "week_start", "days_since_jan1").head(4))

weekly = d.group_by("week_start").agg(pl.len().alias("orders")).sort("week_start")
print(weekly)
```
```text
shape: (4, 6)
| ordered    | year | month | weekday | week_start | days_since_jan1 |
| ---        | ---  | ---   | ---     | ---        | ---             |
| str        | i32  | i8    | i8      | date       | i64             |
|------------|------|-------|---------|------------|-----------------|
| 2026-01-05 | 2026 | 1     | 1       | 2026-01-05 | 4               |
| 2026-01-06 | 2026 | 1     | 2       | 2026-01-05 | 5               |
| 2026-01-12 | 2026 | 1     | 1       | 2026-01-12 | 11              |
| 2026-01-13 | 2026 | 1     | 2       | 2026-01-12 | 12              |
shape: (4, 2)
| week_start | orders |
| ---        | ---    |
| date       | u32    |
|------------|--------|
| 2026-01-05 | 2      |
| 2026-01-12 | 2      |
| 2026-01-19 | 2      |
| 2026-01-26 | 1      |
```

`dt.weekday()` counts **Monday as 1** and Sunday as 7 (ISO). `dt.truncate("1w")` rounds a date **down** to the Monday of its week, which makes a perfect `group_by` key for weekly counts. `date - date` gives a **Duration**, and `.dt.total_days()` turns it into a plain number. Other useful pieces: `dt.offset_by("1mo")` to move a date by a month, `pl.date_range(start, end, "1d", eager=True)` to make a column of days, and `dt.replace_time_zone(...)` and `dt.convert_time_zone(...)` when time zones matter.

> **Predict the output.** In the table above, what is `weekday` for order 1 (2026-01-05), and which `week_start` do orders 5 and 7 (2026-01-13 and 2026-01-21) belong to? Work it out from the first printed rows and the weekly table.

<details><summary>Answer</summary>

2026-01-05 was a **Monday**, so `weekday` is `1` and its `week_start` is itself, `2026-01-05`. 2026-01-13 is a Tuesday in the week that starts Monday `2026-01-12`. 2026-01-21 is a Wednesday in the week that starts Monday `2026-01-19`. The weekly table has one row per Monday: the dates `2026-01-05`, `2026-01-12`, `2026-01-19` and `2026-01-26`.

</details>

> **Try it.** The `ordered` column contains the text `bad` for order 4. After parsing with `strict=False`, how many orders does the `weekly` table count in total? Why is it not 8?

<details><summary>Answer</summary>

**7**. Order 4's date became `null`, and `drop_nulls("day")` removed that row before the weekly count. If you had **not** dropped it, `group_by` would have made a `null` group for it and the weekly table would add up to 8. Counting the bad rows separately (`dated["day"].null_count()`) is how you report the data quality problem instead of hiding it.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw the price column [10, 20, null, 5, NaN, 8, 12.5, 30] as 8 coloured cells. Mark the null cell grey with the label 'no value' and the NaN cell red with the label 'a float that is not a number'. Next to it, draw four calculators: sum, mean, max, min. Under each, show the result (NaN, NaN, 30.0, 5.0) in red where the NaN poisoned it (sum and mean). Then draw an arrow 'fill_nan(None)' that turns the red cell grey, and the four calculators now show 85.5, 14.25, 30.0, 5.0 with green ticks."

## 7. The lazy API: scan, plan, collect

### 7.1 A bigger table, written to disk

Lazy execution only shows its value on data that is not tiny. We build a synthetic shop table of **one million rows** (seeded, so everything is repeatable) and write it twice: as CSV and as Parquet. We sort it by date first; section 8 explains why that choice matters.

```python run
rng = np.random.default_rng(14)
n = 1_000_000
shop = pl.DataFrame({
    "order_id": np.arange(n),
    "country":  rng.choice(["DE", "FR", "ES", "IT", "NL"], n),
    "product":  rng.choice([f"p{i:02d}" for i in range(20)], n),
    "price":    rng.gamma(2.0, 15.0, n).round(2),
    "qty":      rng.integers(1, 6, n),
    "ordered":  np.datetime64("2026-01-01") + rng.integers(0, 90, n).astype("timedelta64[D]"),
}).sort("ordered")

shop.write_csv(tmp / "shop.csv")
shop.write_parquet(tmp / "shop.parquet", row_group_size=100_000)

print(shop.shape)
print(shop.head(3))
print("csv     bytes:", (tmp / "shop.csv").stat().st_size)
print("parquet bytes:", (tmp / "shop.parquet").stat().st_size)
```
```text
(1000000, 6)
shape: (3, 6)
| order_id | country | product | price | qty | ordered    |
| ---      | ---     | ---     | ---   | --- | ---        |
| i64      | str     | str     | f64   | i64 | date       |
|----------|---------|---------|-------|-----|------------|
| 81       | DE      | p16     | 3.7   | 1   | 2026-01-01 |
| 89       | IT      | p02     | 15.47 | 5   | 2026-01-01 |
| 190      | DE      | p08     | 24.18 | 1   | 2026-01-01 |
csv     bytes: 32654044
parquet bytes: 5967320
```

(Machine-specific: the file sizes depend on the library version and its default compression.) The same million rows take **several times less room** in Parquet. Section 8 explains where the saving comes from.

A small helper times a function three times and keeps the best run, so that one slow moment does not mislead us. All timings in this chapter are **measured on the machine that built it**: read them as "about this much slower", never as promises.

```python run
def best_ms(fn, repeat=3):
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return round(min(times) * 1000, 1)

print("helper ready:", callable(best_ms))
```
```text
helper ready: True
```

### 7.2 Eager versus lazy

An **eager** pipeline reads everything, then filters, then picks columns:

```python run
def eager():
    table = pl.read_csv(tmp / "shop.csv")                 # all 6 columns, all 1,000,000 rows
    return table.filter(pl.col("country") == "DE").select("price", "qty")

eager_result = eager()
print(eager_result.shape)
```
```text
(199794, 2)
```

A **lazy** pipeline says the same thing, but starts with `scan_csv` and stops at `.collect()`. Between them, nothing runs:

```python run
lazy_query = (
    pl.scan_csv(tmp / "shop.csv")
    .filter(pl.col("country") == "DE")
    .select("price", "qty")
)
print(type(lazy_query).__name__)
lazy_result = lazy_query.collect()
print(lazy_result.shape, " same answer:", lazy_result.equals(eager_result))
```
```text
LazyFrame
(199794, 2)  same answer: True
```

`lazy_query` is a **LazyFrame**: a plan, not a table. Building it took no time and read no data. `collect()` is the moment of truth: Polars looks at the whole plan, **optimises** it, and runs it once. The answer is identical to the eager one.

| | eager (`DataFrame`) | lazy (`LazyFrame`) |
|---|---|---|
| Created by | `read_csv`, `read_parquet`, `DataFrame(...)` | `scan_csv`, `scan_parquet`, or `df.lazy()` |
| Each verb | runs now | adds a step to the plan |
| You get data with | nothing, it is there | `.collect()` |
| Best for | exploring, small data | pipelines, files, large data |

### 7.3 Reading a plan

`explain()` prints the plan. First the plan **as you wrote it**, then the plan **after optimisation**:

```python run
print("AS WRITTEN")
print(lazy_query.explain(optimized=False))
print()
print("OPTIMISED")
print(lazy_query.explain())
```
```text
AS WRITTEN
SELECT [col("price"), col("qty")]
  FILTER col("country") == "DE"
  FROM
    Csv SCAN [/tmp/tmp1y8n9l25/shop.csv]
    PROJECT */6 COLUMNS
    ESTIMATED ROWS: 1209409

OPTIMISED
simple π 2/2 ["price", "qty"]
  Csv SCAN [/tmp/tmp1y8n9l25/shop.csv]
  PROJECT 3/6 COLUMNS
  SELECTION: col("country") == "DE"
  ESTIMATED ROWS: 1209409
```

(Machine-specific: the **words** of a plan change from one Polars version to the next, and the path is a temporary folder. Read the *ideas*.) Read the two plans from the bottom up:

- **As written**: scan the CSV with `*/6 COLUMNS` (all six), keep the rows where `country == "DE"`, then pick `price` and `qty`.
- **Optimised**: the scan now says `PROJECT 3/6 COLUMNS`. Polars worked out that only three columns matter for this question (`country` for the filter, `price` and `qty` for the result) and **stopped reading the other three**. This is **projection pushdown**. The `SELECTION` line is attached to the scan itself: the filter is applied **while reading**, so rows that do not match never reach the later steps. This is **predicate pushdown**.

Two ideas, one rule: **do the least work as early as possible**. In an eager pipeline, you would have to write the filter and the column choice into `read_csv` arguments by hand. In a lazy one, the optimiser does it for you, in whatever order you wrote the steps.

### 7.4 The schema without the data

A lazy plan knows the **names and types** of its result without running anything:

```python run
print(lazy_query.collect_schema())
print(pl.scan_parquet(tmp / "shop.parquet").collect_schema())
```
```text
Schema({'price': Float64, 'qty': Int64})
Schema({'order_id': Int64, 'country': String, 'product': String, 'price': Float64, 'qty': Int64, 'ordered': Date})
```

For a Parquet file this is almost free, because the schema is stored in the file's footer. For a CSV, Polars reads the first rows and **guesses** the types (`infer_schema_length`, default 100 rows). Section 11 shows where a guess goes wrong.

### 7.5 Is lazy faster?

On the test machine, with the best of three runs:

```python run
print("eager read_csv + filter      :", best_ms(eager), "ms")
print("lazy scan_csv + filter       :", best_ms(lambda: lazy_query.collect()), "ms")
parquet_query = (
    pl.scan_parquet(tmp / "shop.parquet")
    .filter(pl.col("country") == "DE")
    .select("price", "qty")
)
print("lazy scan_parquet + filter   :", best_ms(lambda: parquet_query.collect()), "ms")
print("(machine-specific timings, best of 3 on 1,000,000 rows)")
```
```text
eager read_csv + filter      : 46.2 ms
lazy scan_csv + filter       : 27.5 ms
lazy scan_parquet + filter   : 4.8 ms
(machine-specific timings, best of 3 on 1,000,000 rows)
```

Read the pattern, not the exact numbers: the lazy CSV query is usually a little faster than the eager one (it reads only three columns' worth of work), and the **Parquet** query is several times faster again, because the file layout lets it skip the columns and blocks it does not need (section 8). With one million rows, everything is fast; the gaps grow with the size of the data.

Two more lazy tools that you will meet:

- `sink_parquet(path)` runs a lazy query and writes the result **straight to a file** without building the full table in memory first. It is how you convert a big CSV to Parquet on a small laptop: `pl.scan_csv("big.csv").sink_parquet("big.parquet")`.
- `collect(engine="streaming")` asks Polars to process the data **in chunks**, so a query over data larger than memory can still finish. Not every operation can stream; Polars falls back to the normal engine when one cannot.

> **Predict the output.** You write `pl.scan_parquet(path).filter(pl.col("country") == "DE")` and stop, with no `collect()`. How many rows does Polars read from the file at that moment?

<details><summary>Answer</summary>

**None.** The line only builds a plan. At most Polars reads the file's footer to learn the schema. Rows are read when you call `collect()` (or `sink_parquet`, which runs the query and writes the result). This is why a typo in a column name inside a long lazy chain may show up only at `collect()`, and why `collect_schema()` is a good cheap check while you build a query.

</details>

> **Try it.** Your query is `pl.scan_csv(f).select("price").filter(pl.col("qty") > 3)`. The filter uses `qty`, but `qty` was dropped by the `select` before it. Will the optimiser fix this for you, or will it fail? What do you do about it?

<details><summary>Answer</summary>

It **fails** with a `ColumnNotFoundError` (when you call `collect()` or `collect_schema()`): after `select("price")`, the column `qty` no longer exists, and the optimiser reorders steps only when the answer stays the same. The fix is to filter first, then select: `.filter(pl.col("qty") > 3).select("price")`. The optimiser will then read just `qty` and `price`.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a query plan as a tree read from the bottom up. Version A, 'as written': three boxes stacked, bottom 'SCAN shop.csv (6 columns)', middle 'FILTER country == DE', top 'SELECT price, qty'. Version B, 'optimised': two boxes stacked, bottom 'SCAN shop.csv (3 of 6 columns, filter applied while reading)' and top 'SELECT price, qty'. Colour the three columns that are not needed (order_id, product, ordered) grey and fading in B, and add a note 'projection pushdown' pointing to the columns and 'predicate pushdown' pointing to the filter."

## 8. Parquet: the layout of the file

### 8.1 The layout

A Parquet file is built in layers. From the outside in:

```text
file
 ├── row group 0        (a block of rows, for example 100,000 of them)
 │    ├── column chunk: order_id     (all values of this column for these rows)
 │    │    └── pages                  (small units, compressed one by one)
 │    ├── column chunk: country
 │    └── ...
 ├── row group 1
 │    └── ...
 └── footer             (schema + for every column chunk: min, max, null count, size, encoding)
```

Three ideas follow from this picture:

1. **Column by column.** To read `price` only, a reader jumps to the `price` chunks and ignores the rest of the file. That is **column pruning**.
2. **Statistics in the footer.** Each column chunk records its **min and max**. A filter such as `ordered == 2026-02-15` can skip every row group whose range does not contain that date, **without reading its data**. That is **row group skipping**.
3. **Types and nulls are part of the file.** Nothing is guessed when you read it back.

Let us look at a real file. The pyarrow module reads the **metadata** without reading the data:

```python run
meta = pq.read_metadata(tmp / "shop.parquet")
print("rows          :", meta.num_rows)
print("row groups    :", meta.num_row_groups)
print("columns       :", meta.num_columns)
print("schema (types):")
print(pq.read_schema(tmp / "shop.parquet"))
```
```text
rows          : 1000000
row groups    : 10
columns       : 6
schema (types):
order_id: int64
country: large_string
product: large_string
price: double
qty: int64
ordered: date32[day]
```

`read_schema` returned in a blink: the types come from the footer. Note the pyarrow names for the types: `int64`, `double` (a float64), `date32[day]` (a Date), and `string` or `large_string` (text).

### 8.2 Statistics: the reason a filter can skip data

```python run
def row_group_ranges(path, column):
    meta = pq.read_metadata(path)
    rows = []
    for i in range(meta.num_row_groups):
        rg = meta.row_group(i)
        for j in range(rg.num_columns):
            col = rg.column(j)
            if col.path_in_schema == column:
                stats = col.statistics
                rows.append((i, rg.num_rows, stats.min, stats.max))
    return rows

ranges = row_group_ranges(tmp / "shop.parquet", "ordered")
for i, count, lo, hi in ranges:
    print(f"row group {i}: {count:,} rows, ordered from {lo} to {hi}")
```
```text
row group 0: 100,000 rows, ordered from 2026-01-01 to 2026-01-09
row group 1: 100,000 rows, ordered from 2026-01-09 to 2026-01-18
row group 2: 100,000 rows, ordered from 2026-01-18 to 2026-01-27
row group 3: 100,000 rows, ordered from 2026-01-27 to 2026-02-05
row group 4: 100,000 rows, ordered from 2026-02-05 to 2026-02-14
row group 5: 100,000 rows, ordered from 2026-02-14 to 2026-02-23
row group 6: 100,000 rows, ordered from 2026-02-23 to 2026-03-04
row group 7: 100,000 rows, ordered from 2026-03-04 to 2026-03-13
row group 8: 100,000 rows, ordered from 2026-03-13 to 2026-03-22
row group 9: 100,000 rows, ordered from 2026-03-22 to 2026-03-31
```

The data was **sorted by date** before writing, so the row groups are like shelves in a library: each one covers its own stretch of dates, and they hardly overlap. Now a question: which row groups could contain the day `2026-02-15`?

```python run
import datetime as dt

def candidates(ranges, day):
    return [i for i, _, lo, hi in ranges if lo <= day <= hi]

day = dt.date(2026, 2, 15)
print("row groups that could hold", day, ":", candidates(ranges, day), "of", len(ranges))
```
```text
row groups that could hold 2026-02-15 : [5] of 10
```

Only the groups whose `[min, max]` range contains the day need to be read. A reader that uses the statistics (Polars and DuckDB both do) opens a **small part** of the file and skips the rest.

Now the experiment that teaches the main lesson. We write the **same rows in random order** and look at the same statistics:

```python run
shuffled = shop.sample(fraction=1.0, shuffle=True, seed=1)
shuffled.write_parquet(tmp / "shuffled.parquet", row_group_size=100_000)
ranges_shuffled = row_group_ranges(tmp / "shuffled.parquet", "ordered")
for i, count, lo, hi in ranges_shuffled[:3]:
    print(f"row group {i}: ordered from {lo} to {hi}")
print("...")
print("row groups that could hold", day, ":", len(candidates(ranges_shuffled, day)), "of", len(ranges_shuffled))
```
```text
row group 0: ordered from 2026-01-01 to 2026-03-31
row group 1: ordered from 2026-01-01 to 2026-03-31
row group 2: ordered from 2026-01-01 to 2026-03-31
...
row groups that could hold 2026-02-15 : 10 of 10
```

In the shuffled file **every** row group spans the whole range (January 1st to the end of March), so the statistics cannot rule any of them out: the filter must read all ten. The data is exactly the same; only the **order** changed. This is why you **sort (or cluster) a file by the column you filter on most, before you write it**.

### 8.3 Compression and encoding

Because a column holds values of one type, and often repeated values, Parquet compresses and encodes it before it writes it. You can see the encoding in the metadata:

```python run
col = pq.read_metadata(tmp / "shop.parquet").row_group(0).column(1)
print("column      :", col.path_in_schema)
print("encodings   :", col.encodings)
print("compression :", col.compression)
print("compressed  :", col.total_compressed_size, "bytes")
print("uncompressed:", col.total_uncompressed_size, "bytes")
```
```text
column      : country
encodings   : ('PLAIN', 'RLE', 'RLE_DICTIONARY')
compression : ZSTD
compressed  : 33515 bytes
uncompressed: 37613 bytes
```

`RLE_DICTIONARY` is the **dictionary encoding**: the five distinct country codes are stored once in a small dictionary, and every row stores only a tiny index into it. Look at the numbers: 100,000 country codes take only about 37,600 bytes **before** compression, which is three bits per row (enough for five different values). A column of repeated text shrinks a lot before the compression codec even starts. (Machine-specific: the sizes.)

The compression **codec** is a choice you make when you write:

```python run
sizes = {}
for codec in ["uncompressed", "snappy", "lz4", "zstd", "gzip"]:
    path = tmp / f"codec_{codec}.parquet"
    shop.write_parquet(path, compression=codec, row_group_size=100_000)
    sizes[codec] = path.stat().st_size
for codec, size in sizes.items():
    print(f"{codec:13s} {size:>12,} bytes  {size / sizes['uncompressed']:.0%} of uncompressed")
print(f"{'csv':13s} {(tmp / 'shop.csv').stat().st_size:>12,} bytes")
```
```text
uncompressed    17,393,814 bytes  100% of uncompressed
snappy          10,285,685 bytes  59% of uncompressed
lz4             10,272,312 bytes  59% of uncompressed
zstd             5,967,320 bytes  34% of uncompressed
gzip             6,105,184 bytes  35% of uncompressed
csv             32,654,044 bytes
```

(Machine-specific: sizes depend on the library version and its settings.) How to choose:

| Codec | Size | Speed | Typical use |
|---|---|---|---|
| `uncompressed` | biggest | fastest to write and read | rarely; debugging |
| `snappy`, `lz4` | medium | very fast | data read many times, where speed matters more than space |
| `zstd` | small | fast, with a tunable level | **a good default** for most analysis files |
| `gzip` | small | slower | compatibility with old tools |

On this table zstd and gzip came out close in size. zstd is usually the faster of the two, but measure on your own data if speed matters. The default in your Polars version may change, so write `compression="zstd"` explicitly when the choice matters.

### 8.4 Types and nulls survive the trip

CSV forgets everything but text. Parquet remembers. We write a small table with several types and nulls and read it back:

```python run
typed = pl.DataFrame({
    "id":    pl.Series([1, 2, 3], dtype=pl.Int32),
    "day":   [dt.date(2026, 1, 5), None, dt.date(2026, 3, 1)],
    "price": [1.5, None, float("nan")],
    "name":  ["Asha", None, "Chen"],
    "ok":    [True, False, None],
})
typed.write_parquet(tmp / "typed.parquet")
back = pl.read_parquet(tmp / "typed.parquet")
print("same schema :", back.schema == typed.schema)
print("same values :", back.equals(typed))
print(back.schema)

typed.write_csv(tmp / "typed.csv")
from_csv = pl.read_csv(tmp / "typed.csv")
print("through CSV :", from_csv.schema)
```
```text
same schema : True
same values : True
Schema({'id': Int32, 'day': Date, 'price': Float64, 'name': String, 'ok': Boolean})
through CSV : Schema({'id': Int64, 'day': String, 'price': Float64, 'name': String, 'ok': Boolean})
```

Through Parquet the table comes back **exactly**: `Int32` is still `Int32`, the `Date` is still a `Date`, the `null`s are nulls, and the `NaN` is still a `NaN`. Through CSV, the same table lost the 32-bit width (`Int32` came back as `Int64`) and the `Date` came back as plain text: the file had no way to say it was a date. This is the "types" half of the answer to *why Parquet*.

### 8.5 When CSV is still the right answer

Parquet is not a better CSV for everything:

| Choose CSV when | Choose Parquet when |
|---|---|
| a person must open it in Excel or a text editor | the file is read by programs |
| the file is tiny (a few hundred rows) | the file has many rows or many columns |
| you must exchange data with a tool that only reads CSV | you read a few columns of many |
| you want to `grep` it, diff it in git, or read it in a code review | types and nulls must survive exactly |
| a one-off hand-off that is thrown away | the same file is queried many times |

A good rule: **CSV for people and for the edge of your system, Parquet for the inside**. Raw data arrives as CSV; clean it once, then store it as Parquet for every later step.

> **Try it.** You have a 50 MB CSV and an analysis that uses only 3 of its 40 columns, and you run it every day. Give three reasons that converting to Parquet will help, and one reason it might not be worth it.

<details><summary>Answer</summary>

Help: (1) **column pruning**, because Polars reads only the 3 columns it needs instead of parsing all 40 as text; (2) **types are stored**, so no re-guessing and no wrong guesses each day; (3) **a smaller file** thanks to column-wise compression and dictionary encoding, so less disk and less to read. It might not be worth it if the file is read **only once** (the conversion costs about as much as the read you save), or if a person must also open the same file in Excel.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a Parquet file as a stack of 10 horizontal bands (row groups), each divided into 6 vertical column chunks, with a footer strip at the bottom. In the footer, write min/max for the 'ordered' column of each band. Show two copies side by side. Left, 'sorted by date': the min/max ranges are 1-9 Jan, 10-18 Jan, ... stepping forward with no overlap; a search for 15 Feb lights up only one band. Right, 'shuffled': every band shows 1 Jan - 31 Mar; a search for 15 Feb lights up all ten bands."

## 9. Reading, writing and partitioned datasets

### 9.1 Read only what you need

Three ways to read less:

```python run
only_two = pl.read_parquet(tmp / "shop.parquet", columns=["order_id", "price"])
print("columns:", only_two.columns, " rows:", only_two.height)

first_rows = pl.read_parquet(tmp / "shop.parquet", n_rows=3)
print(first_rows.select("order_id", "country", "ordered"))

print("read all columns  :", best_ms(lambda: pl.read_parquet(tmp / "shop.parquet")), "ms")
print("read price only   :", best_ms(lambda: pl.read_parquet(tmp / "shop.parquet", columns=["price"])), "ms")
print("(machine-specific timings, best of 3)")
```
```text
columns: ['order_id', 'price']  rows: 1000000
shape: (3, 3)
| order_id | country | ordered    |
| ---      | ---     | ---        |
| i64      | str     | date       |
|----------|---------|------------|
| 81       | DE      | 2026-01-01 |
| 89       | IT      | 2026-01-01 |
| 190      | DE      | 2026-01-01 |
read all columns  : 16.1 ms
read price only   : 4.8 ms
(machine-specific timings, best of 3)
```

`columns=[...]` returns just those columns, in the order you list them (naming a column that does not exist raises `ColumnNotFoundError`). `n_rows=` stops early. And reading **one** column of six is clearly faster than reading all six: the columns you skip are never touched. With a `scan_parquet` you do not even write these arguments: the optimiser derives them from the query.

### 9.2 A partitioned (hive) dataset

For a very large table, one file is awkward: a daily job must rewrite everything to add one day. The usual answer is **partitioning**: split the table into **folders**, one per value of a column, and put the data for that value inside. The folder name carries the value:

```python run
root = tmp / "by_country"
shop.write_parquet(root, partition_by="country")

for folder in sorted(root.iterdir()):
    files = [f.name for f in folder.iterdir()]
    print(folder.name, "->", files)
```
```text
country=DE -> ['00000000.parquet']
country=ES -> ['00000000.parquet']
country=FR -> ['00000000.parquet']
country=IT -> ['00000000.parquet']
country=NL -> ['00000000.parquet']
```

The folder names have the form `column=value`. This is called a **hive-style** layout, from the Hive project that made it popular; Polars, DuckDB, Spark and pandas all understand it. Read the whole directory as **one table**:

```python run
parts = pl.scan_parquet(root)
print(parts.collect_schema())
print("all rows:", parts.select(pl.len()).collect().item())
print("DE rows :", parts.filter(pl.col("country") == "DE").select(pl.len()).collect().item())
```
```text
Schema({'order_id': Int64, 'country': String, 'product': String, 'price': Float64, 'qty': Int64, 'ordered': Date})
all rows: 1000000
DE rows : 199794
```

Polars saw the directory and rebuilt the table from the files. For the filter on `country`, it opened **only the `country=DE` folder**: the other four folders were skipped without reading a byte. This is **partition pruning**. It is the biggest saving you can get, because it removes whole files.

Look at the plan for the DE query, and notice that it scans one file:

```python run
plan = parts.filter(pl.col("country") == "DE").explain()
print(plan)
```
```text
Parquet SCAN [/tmp/tmp1y8n9l25/by_country/country=DE/00000000.parquet]
PROJECT 5/6 COLUMNS
SELECTION: col("country") == "DE"
ESTIMATED ROWS: 200000
```

(Machine-specific: the plan text and the path.) Only one file is named. A second layer of folders works the same way. Here we partition by country **and** month, and count the files:

```python run
monthly = shop.with_columns(pl.col("ordered").dt.strftime("%Y-%m").alias("month"))
root2 = tmp / "by_country_month"
monthly.write_parquet(root2, partition_by=["country", "month"])
files = sorted(root2.rglob("*.parquet"))
print("files:", len(files))
print(sorted(p.name for p in (root2 / "country=DE").iterdir()))
print(files[0].relative_to(root2))
```
```text
files: 15
['month=2026-01', 'month=2026-02', 'month=2026-03']
country=DE/month=2026-01/00000000.parquet
```

Five countries times three months: fifteen files, in a tree two levels deep.

### 9.3 Choosing a partition column

A partition column should have **few, stable values** that your queries filter on:

| Good | Bad |
|---|---|
| `country`, `year`, `month`, `region`, `status` | `order_id`, `user_id`, a timestamp |
| tens to hundreds of values | millions of distinct values |
| used in most `filter` conditions | never used in a filter |

Partitioning by `order_id` would make **one million folders with one row each**: listing them takes longer than reading the data, and every tiny file has overhead. The problem is called **the small files problem**. Too many partitions is worse than too few. A common rule of thumb is to aim for files of many megabytes, not kilobytes; check your own tools' guidance for the exact range.

Two more facts:

- The partition column is **also stored inside** the files in this Polars version (you can read a single file and still see `country`). Some other tools store it only in the folder name. When you read a **single file** of a hive tree with a tool that drops the column, you lose it. Reading the **whole directory** always restores it.
- The type of a partition column is **inferred from the folder text**. `month=2026-01` comes back as a string; `year=2026` would come back as an integer. If that is wrong for you, cast after reading.

> **Predict the output.** You partition `shop` by `product` (20 values) instead of `country`. A query filters `country == "DE"`. How many files does it have to read? Is partitioning by `product` useful for this query?

<details><summary>Answer</summary>

**All 20.** The query filters on `country`, but the folders are named after `product`, so none of them can be ruled out by their name. (Inside each file, the `country` statistics may help a little, but each file has to be opened.) A partition column pays off only for queries that **filter on it**. Pick the column that your most common queries use.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a folder tree: by_country_month/ with five folders country=DE, FR, ES, IT, NL, each with three folders month=2026-01, 2026-02, 2026-03, each with one file 00000000.parquet. Then show the query 'country == DE and month == 2026-02' as a flashlight that lights up only one path (country=DE, then month=2026-02, then the file) and greys out the other 14 files with a note 'never opened'."

## 10. DuckDB, pyarrow and pandas next to Polars

Polars rarely works alone. Three neighbours matter, and all three read the **same Parquet files** you just wrote.

### 10.1 DuckDB: SQL over a Parquet file

da.07 taught DuckDB. Here is the one fact you need again: DuckDB can query a Parquet file **in place**, with plain SQL, and hand the answer back as a Polars table.

```python run
import duckdb
from polars.testing import assert_frame_equal

parquet_path = (tmp / "shop.parquet").as_posix()
sql_answer = duckdb.sql(f"""
    SELECT country, SUM(price * qty) AS revenue, COUNT(*) AS orders
    FROM '{parquet_path}'
    GROUP BY country
    ORDER BY country
""").pl()

polars_answer = (
    pl.scan_parquet(tmp / "shop.parquet")
    .group_by("country")
    .agg((pl.col("price") * pl.col("qty")).sum().alias("revenue"), pl.len().alias("orders"))
    .sort("country")
    .collect()
)
print(polars_answer.with_columns(pl.col("revenue").round(2)))
assert_frame_equal(sql_answer, polars_answer, check_dtypes=False, abs_tol=1e-6)
print("SQL and Polars agree (floats compared with a tolerance)")
```
```text
shape: (5, 3)
| country | revenue  | orders |
| ---     | ---      | ---    |
| str     | f64      | u32    |
|---------|----------|--------|
| DE      | 1.7987e7 | 199794 |
| ES      | 1.8001e7 | 200331 |
| FR      | 1.8002e7 | 199686 |
| IT      | 1.7929e7 | 199767 |
| NL      | 1.7981e7 | 200422 |
SQL and Polars agree (floats compared with a tolerance)
```

Two engines, one file, one answer. (Polars prints large floats in scientific notation: `1.7987e7` means about 17,987,000.) `.pl()` turns the DuckDB result into a Polars DataFrame. Two details: the sums of floats can differ in the last digits when the order of the additions differs, so we compare with a **tolerance** (`abs_tol`) and never with `==`; and `check_dtypes=False` forgives that DuckDB counts as `Int64` where Polars counts as `UInt32`.

DuckDB can also read a Polars table that is already in memory, by **variable name**, and Polars has SQL of its own:

```python run
small = pl.DataFrame({"country": ["DE", "DE", "FR"], "price": [10.0, 20.0, 5.0]})
print(duckdb.sql("SELECT country, SUM(price) AS total FROM small GROUP BY country ORDER BY country").pl())
print(small.sql("SELECT country, COUNT(*) AS n FROM self GROUP BY country ORDER BY country"))
```
```text
shape: (2, 2)
| country | total |
| ---     | ---   |
| str     | f64   |
|---------|-------|
| DE      | 30.0  |
| FR      | 5.0   |
shape: (2, 2)
| country | n   |
| ---     | --- |
| str     | i64 |
|---------|-----|
| DE      | 2   |
| FR      | 1   |
```

Use **SQL** when the question is easy to say in SQL or when a teammate already has the query. Use **expressions** when the question is a step in a Python program. Neither is "more correct", and the data stays where it is.

### 10.2 pyarrow: the layer underneath

Polars stores its columns in the **Arrow** format, the same memory layout that pyarrow, DuckDB and many other tools use. That is why moving a table between them is cheap, often without copying the data:

```python run
arrow_table = small.to_arrow()
print(type(arrow_table).__name__, arrow_table.schema.names)
print("back to Polars, equal:", pl.from_arrow(arrow_table).equals(small))

de = pq.read_table(tmp / "shop.parquet", filters=[("country", "=", "DE")], columns=["order_id", "price"])
print("pyarrow filtered read:", de.num_rows, "rows,", de.column_names)
```
```text
Table ['country', 'price']
back to Polars, equal: True
pyarrow filtered read: 199794 rows, ['order_id', 'price']
```

`pq.read_table(..., filters=[...], columns=[...])` is pyarrow's version of predicate and projection pushdown, using the same Parquet statistics from section 8. It is the tool when you need the **metadata** (section 8) or must hand data to a library that wants an Arrow table.

### 10.3 pandas: convert at the edge

Most plotting, scikit-learn and statsmodels code wants a pandas DataFrame. Polars converts both ways. But the two libraries disagree about missing values and about dates, so **look at what changes**:

```python run
mixed = pl.DataFrame({
    "country": ["DE", "DE", "FR"],
    "price":   [10.0, None, 5.0],
    "qty":     [1, None, 3],
    "day":     [dt.date(2026, 1, 5), None, dt.date(2026, 1, 7)],
})
as_pandas = mixed.to_pandas()
print(as_pandas.dtypes.to_dict())
print(as_pandas)
round_trip = pl.from_pandas(as_pandas)
print(round_trip.schema)
```
```text
{'country': <StringDtype(na_value=nan)>, 'price': dtype('float64'), 'qty': dtype('float64'), 'day': dtype('<M8[ms]')}
  country  price  qty        day
0      DE   10.0  1.0 2026-01-05
1      DE    NaN  NaN        NaT
2      FR    5.0  3.0 2026-01-07
Schema({'country': String, 'price': Float64, 'qty': Float64, 'day': Datetime(time_unit='ms', time_zone=None)})
```

Read what happened:

- **`qty` was an integer column with a `null`.** pandas has no plain integer column that can hold a missing value, so the column became `float64` and the `null` became `NaN`. The way back gives `Float64`, **not** the `Int64` you started with.
- **`day` was a `Date`** and came back as a datetime (`Datetime(ms)`): pandas has no pure date type in its default dtypes.
- The `null` in `price` became `NaN` on the way to pandas, and **back to `null`** on the way from pandas (`from_pandas` turns `NaN` into `null` by default).
- pandas' **index** is not carried over: `from_pandas` drops it.

If you want to keep the exact types, ask pandas to use the Arrow types: `mixed.to_pandas(use_pyarrow_extension_array=True)` keeps `int64` and `date32` and uses a real missing marker. Better still: **stay in Polars** until the last moment, and convert only the small table that a plot or a model needs.

| Job | Reach for |
|---|---|
| a pipeline over files, transformations, joins, group-bys | **Polars** (lazy) |
| a question you or a teammate already wrote in SQL | **DuckDB** |
| Parquet metadata, filtered reads, exchange with other libraries | **pyarrow** |
| plotting, scikit-learn, statsmodels, existing pandas code | **pandas** at the end |

> **Predict the output.** A Polars table has an `Int64` column `qty` with no nulls at all. After `to_pandas()`, what is its dtype? And if one value were `null`?

<details><summary>Answer</summary>

Without any `null`, pandas keeps an integer: `int64`. With one `null`, pandas turns the column into `float64` and the `null` into `NaN` (as in the table above). So **the same column changes type depending on whether a value is missing**, which is why you should check dtypes after a conversion and not assume them.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a hub-and-spoke diagram. In the centre, a box 'Parquet file (Arrow-style columns)'. Four spokes: 'Polars (expressions, lazy)', 'DuckDB (SQL)', 'pyarrow (metadata, filters)', 'pandas (plots, scikit-learn)'. Label the pandas spoke with a small warning triangle and the note 'int + null becomes float + NaN; Date becomes datetime; index added'. Show that the other three spokes are plain arrows with the note 'same columns, no change of types'."

## 11. Common traps

### 11.1 The sum that prints NaN

A single `NaN` poisons `sum` and `mean` (section 6.1), while `null` is skipped. **Check** with `is_nan().sum()` on float columns you did not make yourself, and turn the `NaN` into `null` with `fill_nan(None)` before you aggregate.

### 11.2 Comparing to None

`pl.col("x") == None` is `null` on every row and keeps nothing. Use `is_null()` and `is_not_null()`.

### 11.3 Forgetting the parentheses

`pl.col("a") > 1 & pl.col("b") < 5` does not mean what it looks like, because `&` binds tighter than `>`. Write `(pl.col("a") > 1) & (pl.col("b") < 5)`, every time.

### 11.4 A filter that quietly drops the nulls

A filter keeps only `True`. A row where the tested value is `null` is **not** kept, and no message tells you. Compare the row count before and after any filter that matters, and count the nulls of the column you filter on.

```python run
before = orders.height
kept = orders.filter(pl.col("qty") != 1).height
print("rows before:", before, " kept:", kept, " qty nulls:", orders["qty"].null_count())
```
```text
rows before: 8  kept: 4  qty nulls: 1
```

Eight rows, four kept, three with `qty == 1` removed, and **one with a missing qty also removed**, without a word. The count of nulls explains the gap.

### 11.5 A CSV whose type guess was wrong

`read_csv` and `scan_csv` look at the **first rows** (100 by default) to guess each column's type. If the surprise comes later, the read fails, or worse, quietly gives you the wrong type:

```python run
messy_text = "id,amount\n" + "\n".join(f"{i},{i}" for i in range(1, 201)) + "\n201,n/a\n"
messy_file = tmp / "messy.csv"
messy_file.write_text(messy_text, encoding="utf-8")

try:
    pl.read_csv(messy_file, infer_schema_length=100)
except Exception as exc:
    print("default guess :", type(exc).__name__ + ":", str(exc).splitlines()[0][:100])

print("look at all rows:", pl.read_csv(messy_file, infer_schema_length=None).schema)
print("force a type    :", pl.read_csv(messy_file, schema_overrides={"amount": pl.String}).schema)
print("everything text :", pl.read_csv(messy_file, infer_schema=False).schema)
```
```text
default guess : ComputeError: could not parse `n/a` as dtype `i64` at column 'amount' (column number 2)
look at all rows: Schema({'id': Int64, 'amount': String})
force a type    : Schema({'id': Int64, 'amount': String})
everything text : Schema({'id': String, 'amount': String})
```

The first 100 rows said `amount` was an integer; row 201 said `n/a`, and the read failed. Three ways out: let Polars look at **all** rows (`infer_schema_length=None`, slower), **name the type** you want for the troublesome column (`schema_overrides`), or read **everything as text** (`infer_schema=False`) and convert deliberately. The last is the safest start for **dirty** data, and it is the one section 12 uses.

### 11.6 Joins that multiply rows

A key that is not unique on the side you thought was unique makes the join return **more** rows than the left table. Add `validate="m:1"` (section 5.3) and check the row count after every join.

### 11.7 Relying on group order

`group_by` returns groups in no promised order. Add `.sort(...)`, or `maintain_order=True` when you really need first-seen order.

### 11.8 Using Python where an expression exists

`map_elements(lambda ...)` calls a Python function **once per value**, on one core, with no optimisation, which throws away what Polars is good at. Before you write one, look for an expression (`str`, `dt`, `when/then`, `replace`). Keep `map_elements` for the rare case that has no expression.

### 11.9 Collecting too early

Writing `.collect()` after every step turns a lazy pipeline into an eager one: the optimiser never sees the whole question. Stay lazy from `scan_*` until the **last** line, and call `collect()` once.

### 11.10 Parquet written in a bad order, or in too many pieces

An **unsorted** file has overlapping row group ranges and cannot be skipped (section 8.2). **Too many partitions** make thousands of tiny files (section 9.3). Both are fixed **at write time**: sort by your main filter column, and partition by a few-valued column that your queries use.

### 11.11 Trusting a conversion

`to_pandas()` can change integers to floats and dates to datetimes (section 10.3). After a conversion, print the dtypes.

> **Try it.** Your teammate's report says "average order value is 31.2", computed as `df["price"].mean()` in Polars on a column that comes from a CSV where blanks appear. A colleague gets `NaN` from the same line on a Parquet file produced from a different source. List the two most likely causes.

<details><summary>Answer</summary>

(1) **Blanks read from a CSV become `null`**, and `mean` skips `null`: the 31.2 is the average of the orders that **have** a price, not of all orders. (2) The Parquet file holds a real **`NaN`** (from a pandas export, where `NaN` was the missing marker), and one `NaN` makes the whole mean `NaN`. Both are "missing", and they behave differently. The cure for both: count `null` and `NaN` separately before you average, and decide what to do with them on purpose.

</details>

## 12. Project: a typed, partitioned dataset from a messy CSV

**Goal.** Take a small, dirty order file and turn it into a **typed, partitioned Parquet dataset** that answers a question with one lazy query. Everything below was run, and the outputs are real.

### 12.1 The raw file and the cleaning rules

The raw file is deliberately dirty. We write it to disk as text:

```python run
raw_text = """order_id,country,price,qty,ordered
1001,de,$12.50,2,2026-01-05
1002, FR ,8,1,2026-01-07
1003,DE,n/a,3,2026-01-09
1004,es,15.00,x,2026-02-02
1002, FR ,8.5,1,2026-01-07
1005,,20,2,03/02/2026
1006,FR,"1,200.00",1,2026-02-10
1007,DE,9.99,4,not a date
,ES,5,1,2026-02-11
1008,es,7.25,2,2026-03-01
1009,DE,11,1,2026-03-04
1004,es,15.00,2,2026-02-02
"""
raw_path = tmp / "raw_orders.csv"
raw_path.write_text(raw_text, encoding="utf-8")
raw = pl.read_csv(raw_path, infer_schema=False)
print(raw.schema)
print("raw rows:", raw.height)
```
```text
Schema({'order_id': String, 'country': String, 'price': String, 'qty': String, 'ordered': String})
raw rows: 12
```

Everything is read as text first (`infer_schema=False`), so that no guess can go wrong. Look for the dirt before you read on: letters in lower case and spaces; a `$` and a thousands comma in the price; `n/a`; a quantity `x`; two date formats and one that is not a date; a missing country; a missing order id; and two orders (1002, 1004) that appear **twice**, the second time as a correction.

The rules, written down **before** the code:

1. `country`: remove spaces, upper-case, empty becomes `null`.
2. `price`: remove `$` and `,`; anything that is still not a number becomes `null`.
3. `qty`: an integer, or `null`.
4. `ordered`: two accepted formats, `2026-01-05` and day/month/year `03/02/2026` (3 February); anything else is `null`.
5. A row **without an order id** is dropped.
6. An order id that appears twice keeps the **last** row (it is the correction).
7. Add `total = price * qty` and a `month` text like `2026-02`; an unknown date gets the month `unknown`.

### 12.2 One lazy cleaning function

```python run
def clean(path):
    col = pl.col
    return (
        pl.scan_csv(path, infer_schema=False)
        .filter(col("order_id").is_not_null())                           # rule 5
        .with_columns(
            col("country").str.strip_chars().str.to_uppercase()          # rule 1
                .replace("", None).alias("country"),
            col("price").str.replace_all(r"[$,]", "")                    # rule 2
                .cast(pl.Float64, strict=False).alias("price"),
            col("qty").cast(pl.Int64, strict=False).alias("qty"),        # rule 3
            pl.coalesce(                                                   # rule 4
                col("ordered").str.to_date("%Y-%m-%d", strict=False),
                col("ordered").str.to_date("%d/%m/%Y", strict=False),
            ).alias("ordered"),
            col("order_id").cast(pl.Int64).alias("order_id"),
        )
        .unique(subset="order_id", keep="last", maintain_order=True)      # rule 6
        .with_columns(
            (col("price") * col("qty")).alias("total"),                  # rule 7
            col("ordered").dt.strftime("%Y-%m").fill_null("unknown").alias("month"),
        )
        .sort("order_id")
    )

cleaned = clean(raw_path).collect()
print(cleaned)
```
```text
shape: (9, 7)
| order_id | country | price  | qty | ordered    | total  | month   |
| ---      | ---     | ---    | --- | ---        | ---    | ---     |
| i64      | str     | f64    | i64 | date       | f64    | str     |
|----------|---------|--------|-----|------------|--------|---------|
| 1001     | DE      | 12.5   | 2   | 2026-01-05 | 25.0   | 2026-01 |
| 1002     | FR      | 8.5    | 1   | 2026-01-07 | 8.5    | 2026-01 |
| 1003     | DE      | null   | 3   | 2026-01-09 | null   | 2026-01 |
| 1004     | ES      | 15.0   | 2   | 2026-02-02 | 30.0   | 2026-02 |
| 1005     | null    | 20.0   | 2   | 2026-02-03 | 40.0   | 2026-02 |
| 1006     | FR      | 1200.0 | 1   | 2026-02-10 | 1200.0 | 2026-02 |
| 1007     | DE      | 9.99   | 4   | null       | 39.96  | unknown |
| 1008     | ES      | 7.25   | 2   | 2026-03-01 | 14.5   | 2026-03 |
| 1009     | DE      | 11.0   | 1   | 2026-03-04 | 11.0   | 2026-03 |
```

Check it row by row against the rules. 1002 shows `8.5` (the correction won) and 1004 shows `qty` 2 (the corrected row won). 1006's `"1,200.00"` became `1200.0`. 1005's `03/02/2026` became `2026-02-03`. 1007's date is `null` and its month is `unknown`. 1003 has no price, so no total. The row with no order id is gone: twelve raw rows, nine clean ones (one dropped, two replaced by their corrections).

Because the function returns a **LazyFrame** until `collect()`, nothing was read until the last line. Also, `.replace("", None)` is how a text expression turns the empty string into `null`.

### 12.3 A quality report

Before you trust the result, count what went wrong, using the raw and the clean table side by side:

```python run
report = {
    "raw rows": raw.height,
    "rows without order id": raw["order_id"].null_count(),
    "duplicate ids removed": raw.filter(pl.col("order_id").is_not_null()).height - cleaned.height,
    "clean rows": cleaned.height,
    "null price": cleaned["price"].null_count(),
    "null qty": cleaned["qty"].null_count(),
    "null country": cleaned["country"].null_count(),
    "null date": cleaned["ordered"].null_count(),
}
for name, value in report.items():
    print(f"{name:24s} {value}")
print(cleaned.schema)
```
```text
raw rows                 12
rows without order id    1
duplicate ids removed    2
clean rows               9
null price               1
null qty                 0
null country             1
null date                1
Schema({'order_id': Int64, 'country': String, 'price': Float64, 'qty': Int64, 'ordered': Date, 'total': Float64, 'month': String})
```

The schema is now **typed**: `Int64`, `String`, `Float64`, `Int64`, `Date`, `Float64`, `String`. A report like this is how you tell the owner of the raw data what was wrong with it.

### 12.4 Write it partitioned, and ask it one question

```python run
dataset = tmp / "orders_dataset"
cleaned.write_parquet(dataset, partition_by="month")
print(sorted(p.name for p in dataset.iterdir()))

summary = (
    pl.scan_parquet(dataset)
    .filter(pl.col("month") != "unknown")
    .group_by("month", "country")
    .agg(pl.col("total").sum().alias("revenue"), pl.len().alias("orders"))
    .sort("month", "country")
    .collect()
)
print(summary)
```
```text
['month=2026-01', 'month=2026-02', 'month=2026-03', 'month=unknown']
shape: (7, 4)
| month   | country | revenue | orders |
| ---     | ---     | ---     | ---    |
| str     | str     | f64     | u32    |
|---------|---------|---------|--------|
| 2026-01 | DE      | 25.0    | 2      |
| 2026-01 | FR      | 8.5     | 1      |
| 2026-02 | null    | 40.0    | 1      |
| 2026-02 | ES      | 30.0    | 1      |
| 2026-02 | FR      | 1200.0  | 1      |
| 2026-03 | DE      | 11.0    | 1      |
| 2026-03 | ES      | 14.5    | 1      |
```

The dataset has one folder per month, including `month=unknown` for the order with the bad date: **bad rows stay visible** instead of vanishing. The summary query is lazy from `scan_parquet` to `collect`, and its `filter` on `month` reads only the folders it needs. Notice the `null` country in February (order 1005), a real row with an unknown country that is still counted.

> **Try it.** Change rule 6 so that an order id appearing twice keeps the **first** row instead of the last. Which two orders change, and what are their new values for `price` and `qty`?

<details><summary>Answer</summary>

Use `keep="first"`. Order **1002** then keeps `price` `8.0` (not `8.5`), and order **1004** keeps `qty` `null` (the text `x` that could not be converted) instead of `2`. The first rule is wrong here because in this file the later row is the correction; which one to keep is a **business rule**, not a technical default. Write it down, as we did, and test it.

</details>

Problem **p019** of this module is a build version of this project, and **p020** asks you to measure the CSV and Parquet gaps on your own machine.

## Summary

- **Polars** is a table library built on Arrow columns, written in Rust. It has no index, uses all cores, and has one `null` for every type. You write **expressions** (`pl.col(...)`), recipes that run only inside a verb.
- The four verbs: `select` (only these columns), `with_columns` (add or replace), `filter` (keep the `True` rows), `sort`. The expressions of one verb run **side by side**: split into a second `with_columns` when one depends on another.
- `group_by(...).agg(...)` shrinks to one row per group, with no promised group order (add `sort`). `.over(...)` keeps every row and puts the group's answer next to it. Ranking ties need a choice: `min`, `dense`, `ordinal`, `average`.
- Joins: `inner`, `left`, `right`, `full`, `semi`, `anti`. `semi` and `anti` return **only left columns** and never repeat a row. A `null` key never matches. Use `validate="m:1"` and check the row count.
- `null` means "no value" and is skipped by `sum` and `mean`. `NaN` is a float value that **poisons** them, and compares as larger than any number. Test with `is_null()` and `is_nan()`; never `== None`. Flag first, then fill.
- Strings live in `.str`, dates in `.dt`. Parse dates with `strict=False` and count the nulls it makes. `dt.truncate("1w")` gives the Monday of the week.
- **Lazy** (`scan_*`, `.lazy()`, `collect()`): Polars builds a plan, then optimises it, with **projection pushdown** (read only the columns needed) and **predicate pushdown** (filter while reading). `explain()` shows the plan; its words change between versions.
- **Parquet** stores columns, types and per-block min/max. Layers: file, row groups, column chunks, pages, footer. Statistics let a filter skip **row groups**, but only when the data is **sorted or clustered** by that column. Dictionary encoding and compression (zstd is a good default) make it small.
- Parquet keeps types and nulls exactly; CSV does not. **CSV for people and the edge of the system, Parquet for the inside.**
- A **hive** partitioned dataset puts the data of each value into a `column=value` folder. A filter on that column opens only the matching folders. Partition by a **few-valued column your queries filter on**; too many partitions cause the small-files problem.
- **DuckDB** runs SQL over Parquet in place; **pyarrow** reads the metadata and shares Arrow memory; **pandas** is for the end of the pipeline, and a conversion can turn integers with nulls into floats and dates into datetimes.
- Dirty data: read everything as text, then convert with named rules, keep the bad rows visible, and write a quality report.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can say what an expression is and why `pl.col("a") * 2` computes nothing by itself.
- [ ] I can choose between `select`, `with_columns` and `filter`, and explain why one `with_columns` cannot use its own new column.
- [ ] I can write a `group_by().agg()` and a `.over()` window and say how many rows each returns.
- [ ] I can name the four rank methods and what they do with ties.
- [ ] I can explain the difference between inner, left, semi and anti joins, and use `validate`.
- [ ] I can explain `null` versus `NaN`, and which one poisons a sum.
- [ ] I can parse a text column to dates with `strict=False` and count the failures.
- [ ] I can read a lazy plan and point to the projection and the predicate pushdown.
- [ ] I can write a Parquet file, read only some columns, and read the schema and the row group statistics without the data.
- [ ] I can explain why an unsorted Parquet file cannot be skipped.
- [ ] I can write a hive-partitioned dataset, read it back lazily, and choose a good partition column.
- [ ] I can run the same question in Polars and in DuckDB SQL, and say what changes when a table goes to pandas.
- [ ] I can say when CSV is still the right choice.

## Further reading

- The Polars user guide (docs.pola.rs): the pages on expressions, the lazy API and "Parquet" match sections 3, 7 and 8. Method names change between versions, so read the page for your version.
- The Apache Parquet documentation (parquet.apache.org): the file format page describes row groups, column chunks, pages and the footer exactly as in section 8.1.
- The pyarrow documentation on `pyarrow.parquet`: `read_metadata`, `read_schema` and `read_table(filters=...)`.
- The DuckDB documentation on reading Parquet files, and da.07 in this course.
- da.04, section 13 in this course: the first Polars section, and shared.02 for Parquet through pyarrow.
- core.25 in this course: `uv add polars pyarrow` and why a lock file keeps the versions steady.
