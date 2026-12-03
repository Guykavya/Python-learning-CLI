## Hint 1

In one `with_columns(...)` call, does the second expression see the column the first one just created, or the original frame? And what is `2.0 * null`?

## Hint 2

```text
row a: price 10.0, qty 2    -> total 10.0*2 = 20.0   qty becomes 3
row b: price null, qty 3    -> total null            qty becomes 4
row c: price 4.0,  qty null -> total null            qty becomes null
row d: price 8.0,  qty 1    -> total 8.0             qty becomes 2
```
Then ask, per line: what does `filter` keep, and what do `sum` and `mean` do with the nulls?
