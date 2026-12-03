# Filter with expressions

Chapter section 3. `filter` keeps the rows where a boolean expression is `True`. Combine conditions with `&` (and), `|` (or) and `~` (not), and put **each comparison in its own parentheses**, because `&` binds tighter than `>=`.

Write `big_orders(df, min_total, countries)`. The frame has the columns `order_id`, `country` and `total` (the total can be null). Return the rows whose `total` is **at least** `min_total` **and** whose `country` is one of the list `countries`, in their original order, with all the columns. A row with a null total is **not** kept (it is not known to be big enough). The input must not be changed.

## Example

```python
df = pl.DataFrame({"order_id": [1, 2, 3, 4],
                   "country": ["DE", "FR", "DE", "ES"],
                   "total": [50.0, 80.0, None, 90.0]})
big_orders(df, 60.0, ["DE", "FR"]).to_dict(as_series=False)
# {'order_id': [2], 'country': ['FR'], 'total': [80.0]}
```
