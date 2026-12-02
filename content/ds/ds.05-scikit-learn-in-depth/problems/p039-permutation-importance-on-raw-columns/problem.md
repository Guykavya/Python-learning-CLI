# Permutation importance on raw columns

Chapter section 11. Coefficients are about *processed* columns. A manager asks about the **raw** ones: "how much does `mileage_km` matter?". Permutation importance answers it for the **whole pipeline**: shuffle one raw column of a held-out table, predict again, and see how much the error grows.

Write `raw_importance(pipe, X_test, y_test, seed)` that returns a `pandas.Series` indexed by the **raw column names** of `X_test` with the mean importance, sorted from largest to smallest. Use `sklearn.inspection.permutation_importance(pipe, X_test, y_test, n_repeats=5, random_state=seed, scoring="neg_mean_absolute_error")` on the **whole pipeline** (not on the model alone).

## Example

```text
raw_importance(pipe, X_test, y_test, seed=0)
year          1.82      # shuffling year makes the error 1.82 lakh worse
mileage_km    0.40
noise_col     0.00
```
