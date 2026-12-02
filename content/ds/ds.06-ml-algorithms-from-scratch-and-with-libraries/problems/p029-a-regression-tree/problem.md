# A regression tree

Chapter section 6.7. A regression tree is the classification tree with a different impurity: the **variance** of `y` in a node (the mean
squared error around the node mean). A leaf predicts the mean of its rows.

Write `RegressionTreeScratch(max_depth=None, min_samples_leaf=1)` with `fit(X, y)` (returns `self`), `predict(X)` and `splits()` (the pre-order
`(feature, round(threshold, 6))` fingerprint). It must grow the same tree as `DecisionTreeRegressor(max_depth=..., min_samples_leaf=..., random_state=0)`.

The gain of a split is `var(parent) − (n_L · var(left) + n_R · var(right)) / n`. With running sums of `y` and `y²` the variance of every
left part is `E[y²] − E[y]²`, all at once.

The four details from chapter section 6.3 that make an exact match possible:

1. Convert `X` to **float32** in `fit` and in prediction (scikit-learn does).
2. A threshold is the **midpoint** `float(v[i]) / 2 + float(v[i + 1]) / 2` of two neighbouring sorted values (in float32 values, the sum
   computed in float64); a row goes left if `x <= threshold`.
3. Two neighbouring values count as different only if `v[i + 1] > v[i] + 1e-7`.
4. Visit the features in index order and replace the best split only when a new gain is larger by more than `1e-12`
   (so the first of two equal splits is kept). A node becomes a leaf when all its `y` are equal, at `max_depth`, when it has fewer than
   `2 · min_samples_leaf` rows, or when no valid split exists; a split is valid only if both children get `≥ min_samples_leaf` rows.

<details><summary>The test data</summary>

```python
def reg_data(seed, n=300):
    r = np.random.default_rng(seed)
    X = r.uniform(-3, 3, (n, 3))
    return X, np.sin(X[:, 0]) * 2 + 0.5 * X[:, 1] ** 2 + r.normal(0, 0.3, n)
```

</details>

## Example

The chapter's depth-4 regression tree matched scikit-learn's structure exactly and its predictions to 8.9e-16.
