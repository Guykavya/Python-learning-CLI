## Hint 1

You have written every model already. The work is making them **interchangeable**: the same four methods, the same shapes, and `recommend` written once. Which model needs a different `fit` signature than in the earlier problems?

## Hint 2

```text
class _Ranker: _remember(train) builds the boolean seen matrix;  recommend(users, k) = top-k of score_matrix() with seen items set to -inf (stable argsort)
Popularity / BiasModel / ItemKNN (builds its own BiasModel) / BiasMF all inherit it and implement fit, predict_pairs, score_matrix
evaluate: for each model: fit; rmse over all test ratings; for the users with a test rating >= 4: precision, NDCG (ideal = min(n_rel, k) hits), coverage
```
