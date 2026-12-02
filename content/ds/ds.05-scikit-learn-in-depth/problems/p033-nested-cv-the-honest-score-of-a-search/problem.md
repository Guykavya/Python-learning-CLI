# Nested CV: the honest score of a search

Chapter section 9.6. `search.best_score_` is the best of many scores on the **same** folds that chose it, so it is optimistic: the more candidates, the more the winner owes to luck. The honest score of the *whole procedure* (search included) comes from **nested** cross-validation: an outer loop holds out rows, and the search runs again, from scratch, inside every outer training part.

Write `nested_cv_score(search, X, y, outer)` that returns a dict:

```text
{"inner_best": best_score_ of the search fitted on ALL rows,
 "nested":     mean score of the search on the outer folds (search refitted inside each outer training part),
 "optimism":   inner_best - nested}
```

`search` is an unfitted `GridSearchCV` (the scores are "higher is better"); `outer` is a cross-validation splitter or a list of folds. The search you are given must **not** be changed or reused unfitted-state-wise: the outer loop works on its own copies.

## Example

```text
nested_cv_score(search, X, y, outer)
  {"inner_best": -0.03, "nested": -0.15, "optimism": 0.12}       # on pure noise the honest R2 is below zero
```
