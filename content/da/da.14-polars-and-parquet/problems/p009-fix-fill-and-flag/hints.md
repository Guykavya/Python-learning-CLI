## Hint 1

Print `was_missing` of the buggy code on the example. Is it `True/False` at all? Then ask: what is `x == None` in Polars (hint: it is not a yes/no for each row), and at which moment in the function is the information "this was missing" still available?

## Hint 2

```text
1. compute the flag FIRST, from the original column:  pl.col("score").is_null()
2. keep it Boolean (no cast to an integer)
3. only then fill the nulls of score
```
Put the flag and the fill in the same `with_columns` call: both expressions read the original column side by side.
