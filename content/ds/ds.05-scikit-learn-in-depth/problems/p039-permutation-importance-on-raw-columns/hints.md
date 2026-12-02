## Hint 1

`permutation_importance` accepts a pipeline and a raw table. What does its result object hold, and what is the order of its values?

## Hint 2

```text
r = permutation_importance(pipe, X_test, y_test, n_repeats=5, random_state=seed, scoring="neg_mean_absolute_error")
Series(r.importances_mean, index=X_test.columns).sort_values(ascending=False)
```
