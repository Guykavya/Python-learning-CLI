# Boosting for classification

Chapter section 8.4. For binary classification the boosted model predicts the **log-odds** `F`, with `p = σ(F)`:

1. `F₀ = log(p̄ / (1 − p̄))` where `p̄ = mean(y)` (store it as `init_`).
2. Each stage: `p = σ(F)`, residual `g = y − p` (the negative gradient of the log loss).
3. Fit `DecisionTreeRegressor(max_depth, min_samples_leaf, random_state=0)` to `g`.
4. Replace each leaf's value by a **Newton step**: `Σ g / Σ p(1 − p)` over the training rows in that leaf (use `tree.apply(X)` to find each
   row's leaf).
5. `F ← F + learning_rate × (new leaf value of each row)`.

Write `BoostClassifierScratch(n_estimators=50, learning_rate=0.1, max_depth=3, min_samples_leaf=1)` with `fit(X, y)` (`y` in {0, 1}),
`decision_function(X)` (the log-odds), `predict_proba(X)` (two columns) and `predict(X)`.

The tests match `GradientBoostingClassifier(..., random_state=0).decision_function` on the **training** rows to 1e-9 (with
`min_samples_leaf=5`) and require test accuracy within 0.02 of it. (On new rows the decision function can differ through tied splits, as in
p033.)

<details><summary>The data generators the tests use (chapter section 13.3)</summary>

```python
def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)
```

</details>
