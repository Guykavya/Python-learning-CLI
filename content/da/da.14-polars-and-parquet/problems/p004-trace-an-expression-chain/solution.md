## Approach

Build the table after `with_columns` on paper:

| name | total (old qty) | qty (+1) |
|---|---|---|
| a | 20.0 | 3 |
| b | null | 4 |
| c | null | null |
| d | 8.0 | 2 |

Both expressions read the **original** `qty`, so `total` uses 2 and 3 and 1, not 3 and 4 and 2.

## The output

```text
[20.0, None, None, 8.0]
[3, 4, None, 2]
['a']
['b', 'c']
28.0 14.0
1 4
```

- `total > 10` is `True` for a only; for b and c it is null, and `filter` drops everything that is not `True`; d has 8.0.
- `is_null()` returns `True` for b and c.
- `sum` skips nulls: 20.0 + 8.0 = 28.0. `mean` divides by the 2 non-null values: 14.0.
- `df` itself is unchanged (`with_columns` returned a new frame): one null in `qty`, height 4.

## Another way to check

Run the code once you have your answer. To see the side-by-side rule, split it into two `with_columns` calls and watch `total` change to `30.0`.
