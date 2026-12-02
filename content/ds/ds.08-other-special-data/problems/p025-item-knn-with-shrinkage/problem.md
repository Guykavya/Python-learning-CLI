# Item-kNN with shrinkage

Chapter section 11. **Item-based collaborative filtering**: two movies are similar if the same people rated them alike. To predict, look at the other movies the user has rated, weigh each by its similarity to the target, and combine. Steps:

1. **Residuals**: `res[u, i] = rating − base.predict_pairs(u, i)` for every training rating (the base model removes "this user rates everything high"); an unobserved cell has residual 0. Build the dense matrix `Rc` (`n_users × n_items`).
2. **Similarity** of items `a`, `b`: the cosine of their residual columns, `Rc[:, a] · Rc[:, b] / (‖Rc[:, a]‖ · ‖Rc[:, b]‖)` (norms clipped at `1e-12`); the diagonal is set to 0.
3. **Shrinkage**: multiply by `co / (co + shrinkage)`, where `co[a, b]` is the number of users who rated **both** items (a similarity resting on two raters is noise).
4. Keep only the **`k` strongest neighbours** of every item: in each row set to 0 all entries except the `k` with the largest `|S|`.

Write `ItemKNN(k=30, shrinkage=10)` with:

- `fit(train, n_users, n_items, base)`: `base` is any object with `predict_pairs(u, i)`; sets `S_` (the item × item matrix after step 4) and `Rc_`; returns `self`;
- `predict_pairs(u, i)`: `base.predict_pairs(u, i) + Σ_j S_[i, j]·Rc_[u, j] / max(Σ_j |S_[i, j]| · [Rc_[u, j] ≠ 0], 1e-9)`, clipped to [1, 5];
- `score_matrix()`: the ranking score `np.maximum(Rc_, 0) @ np.maximum(S_, 0)` (how strongly the items the user liked point at each candidate);
- `recommend(users, k)`: the `k` items with the highest score among those the user has **not** rated, best first (ties: smaller item id). Returns an integer array `(len(users), k)`.

The tests compare `S_` and the predictions with a slow loop version on a 6 × 5 matrix, and check that no seen item is ever recommended.

## Example

```text
two items rated alike by many users: cosine 0.9, but only 2 users rated both, shrinkage 10  ->  0.9 · 2/12 = 0.15
```
