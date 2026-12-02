## Hint 1

You have written every class already (p004, p056, p057, p058, p059). Collect them, then make `comparison_report` a list of five tuples
`(model, metric, ours, sklearn, max_diff)` turned into a DataFrame. What must each `max_diff` compare so that a bug cannot hide behind a good
metric?

## Hint 2

```text
rows = []
fit ours and sklearn on the same data -> rows.append((name, metric, metric_ours, metric_sk, max |params_ours - params_sk|))
... five times, in the table's order ...
df = DataFrame(rows, columns=[...5 names...]); df["ok"] = df["max_diff"] <= 1e-6
```
