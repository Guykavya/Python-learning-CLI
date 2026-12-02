# Same folds for every model

Chapter section 8. Comparing models on **different** folds mixes the difference between the models with the difference between the folds. Write `compare_models(models, X, y, cv)`:

- `models` is a dict `{name: unfitted estimator}`; `cv` is a list of `(train_index, test_index)` pairs made by the caller.
- Score every model on **every fold of `cv`** with the mean absolute error (a positive number, lower is better).
- Return a `pandas.DataFrame` with **one row per fold** and **one column per model**, columns in the order of the dict.

## Example

```text
compare_models({"ridge": Ridge(), "tree": DecisionTreeRegressor()}, X, y, cv)

        ridge   tree
0       1.31   1.80
1       1.27   1.95
2       1.40   1.77        # row i = fold i for both models
```
