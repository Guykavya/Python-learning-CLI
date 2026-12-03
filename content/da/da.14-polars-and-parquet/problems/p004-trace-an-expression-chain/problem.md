# Trace: an expression chain

Chapter sections 3 and 6. Two ideas decide this output. The expressions of one `with_columns` call all run **side by side** on the *original* columns, and a `null` makes arithmetic null, makes a comparison null (not `False`), and is skipped by `sum` and `mean`.

```python
import polars as pl

df = pl.DataFrame(
    {
        "name": ["a", "b", "c", "d"],
        "price": [10.0, None, 4.0, 8.0],
        "qty": [2, 3, None, 1],
    }
)

out = df.with_columns(
    (pl.col("price") * pl.col("qty")).alias("total"),
    (pl.col("qty") + 1).alias("qty"),
)

print(out["total"].to_list())
print(out["qty"].to_list())
print(out.filter(pl.col("total") > 10)["name"].to_list())
print(out.filter(pl.col("total").is_null())["name"].to_list())
print(out["total"].sum(), out["total"].mean())
print(df["qty"].null_count(), df.height)
```

Hand-trace the program, then write **every line it prints**, in order, in `answer.txt`. Lists print the way Python prints them (`None` for a null). The last two lines each print two values separated by a single space.

Do not run the code before you have written your answer.

## Answer format

One printed line per line of `answer.txt`, exactly as Python prints it.

## After you answer

- Why is `total` for row `a` equal to `20.0` and not `30.0`, even though `qty` is changed in the same call?
- Rows `b` and `c` are missing from the first filter but `b` and `c` appear in the second. Why does `total > 10` not return them, and what would `total <= 10` return for them?
