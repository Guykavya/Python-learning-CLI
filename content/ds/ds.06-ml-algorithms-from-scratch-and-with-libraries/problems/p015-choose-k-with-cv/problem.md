# Choose `k` with CV

Chapter section 4.3. Small `k` follows every wiggle (it scores 100% on its own training rows); large `k` smooths everything. Choose it by
cross-validation.

Write two functions:

- `train_accuracy(X, y, k)`: fit `make_pipeline(StandardScaler(), KNeighborsClassifier(k))` on all rows and return its accuracy **on the
  same rows** (a float).
- `best_k(X, y, ks, cv)`: for each `k` in `ks` compute the mean of `cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(k)), X, y, cv=cv)`.
  Return `(best, scores)` where `scores` is a dict `{k: mean CV accuracy}` and `best` is the `k` with the highest mean; on a tie, the
  **smallest** such `k` (one fixed rule, so the answer does not depend on the order of `ks`).

The scaler must be **inside** the pipeline so that each fold scales with its own training rows.

## Example

On the chapter's cancer training rows: `train_accuracy(X, y, 1)` is `1.0`, while the CV accuracy of `k = 1` (0.950) is below that of `k = 5` (0.967).
