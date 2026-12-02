# Gradient boosting for regression

Chapter sections 8.1 and 8.2. Boosting with squared error is five lines of idea:

1. `F₀ = mean(y)` (store it as `init_`).
2. Residuals `r = y − F`.
3. Fit a small regression tree to `r`.
4. `F ← F + learning_rate · tree(x)`.
5. Repeat `n_estimators` times.

Write `BoostScratch(n_estimators=100, learning_rate=0.1, max_depth=3, min_samples_leaf=1)` with `fit`, `predict` and `staged_predict(X)`
(a generator that yields the predictions after stage 1, 2, …, like scikit-learn's). Use
`DecisionTreeRegressor(max_depth=..., min_samples_leaf=..., random_state=0)` as the tree.

The tests require an **exact** match (1e-9) with `GradientBoostingRegressor(n_estimators, learning_rate, max_depth, min_samples_leaf, random_state=0)`
on training **and** new rows with `min_samples_leaf=5`, and on training rows with `min_samples_leaf=1`. (With leaf size 1 a tie can isolate
the same single point with two different questions; new rows near it may then fall differently: chapter section 8.2.)

## Example

```text
b = BoostScratch(50, 0.1, 3, 5).fit(X, y)
g = GradientBoostingRegressor(n_estimators=50, learning_rate=0.1, max_depth=3, min_samples_leaf=5, random_state=0).fit(X, y)
max |b.predict(X_new) - g.predict(X_new)|   ->  about 4e-15 (measured while writing this problem)
```
