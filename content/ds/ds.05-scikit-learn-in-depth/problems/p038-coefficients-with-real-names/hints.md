## Hint 1

Which slice of the pipeline gives you the names, and which step holds the numbers?

## Hint 2

```text
s = Series(pipe[-1].coef_, index=pipe[:-1].get_feature_names_out())
sort by s.abs() descending, keep the signs
```
