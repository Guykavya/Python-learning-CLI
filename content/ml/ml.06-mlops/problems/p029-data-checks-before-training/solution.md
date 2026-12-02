## Approach

A data check is a function from a table to a list of human-readable problems, so that the CI log tells the author what to fix. Order
matters: the **schema** check comes first and returns alone, because every other check reads columns that might not exist. The other
checks are independent, each adds a message, and a clean table returns the empty list, which is exactly what `assert not problems`
needs in a CI test. Formatting the numbers into the messages (a null rate of 21% against a limit of 2%) saves a debugging session.

## Code

```python
def data_checks(d, ref=None, max_null=0.02, leak_corr=0.95):
    problems = []
    missing_cols = set(NUM + CAT + [TARGET, "customer_id"]) - set(d.columns)
    if missing_cols:
        return [f"schema: missing columns {sorted(missing_cols)}"]
    if d.customer_id.duplicated().any():
        problems.append(f"duplicate customer ids: {int(d.customer_id.duplicated().sum())}")
    for c in NUM + CAT:
        nulls = d[c].isna().mean()
        if nulls > max_null:
            problems.append(f"null rate of {c} is {nulls:.0%} (limit {max_null:.0%})")
    ...                                   # ranges, plans, churn rate, leakage as in the statement
    return problems
```

## Complexity

One pass over each column: `O(rows * columns)`.

## Another way

Libraries such as `pandera` (ds track) or Great Expectations express the same checks as a declarative schema and give nicer reports;
the hand-written version shows what they do. Put the checks in CI as a test on the training file (`assert data_checks(df) == []`), and
treat leakage and "too good to be true" correlations as warnings that a human must read.
