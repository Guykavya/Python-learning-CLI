## Hint 1

Which check must come first, and why can you not run the others if it fails? Which pandas methods give you duplicates, the share of
nulls of a column, the minimum and the maximum, and the correlation of two columns?

## Hint 2

Build one `problems` list and append a string for each failing rule, in the order of the statement. Python formats a fraction as a
percentage with `:.0%` (and `:.1%`). Watch for "above" (`>`) versus "at least".

## Hint 3

```text
missing = required columns - d.columns  ->  return ["schema: missing columns <sorted list>"]
problems = []
duplicates; null rate per column (> max_null); range per numeric column; unknown plans; churn rate not in (0.05, 0.60); |corr| > leak_corr
return problems
```
