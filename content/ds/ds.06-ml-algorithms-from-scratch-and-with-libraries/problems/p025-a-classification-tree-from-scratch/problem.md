# A classification tree from scratch

Chapter sections 6.3 and 6.4. Write `TreeScratch(max_depth=None, min_samples_leaf=1)`, a CART classification tree with the Gini criterion that
grows **the same tree** as `DecisionTreeClassifier(max_depth=..., min_samples_leaf=..., random_state=0)` on data without tied splits.

Methods:

- `fit(X, y)` returns `self` and sets `classes_`.
- `predict_proba(X)`: the class shares of the training rows in the leaf each row falls into (columns follow `classes_`).
- `predict(X)`: the class with the largest share.
- `splits()`: the `(feature, round(threshold, 6))` pairs of all split nodes in **pre-order** (node, then its left subtree, then its right
  subtree), the "fingerprint" of the tree structure.

The four details from chapter section 6.3 that make an exact match possible:

1. Convert `X` to **float32** in `fit` and in prediction (scikit-learn does).
2. A threshold is the **midpoint** `float(v[i]) / 2 + float(v[i + 1]) / 2` of two neighbouring sorted values (in float32 values, the sum
   computed in float64); a row goes left if `x <= threshold`.
3. Two neighbouring values count as different only if `v[i + 1] > v[i] + 1e-7`.
4. Visit the features in index order and replace the best split only when a new gain is larger by more than `1e-12`
   (so the first of two equal splits is kept). A node becomes a leaf when it is pure, at `max_depth`, when it has fewer than
   `2 · min_samples_leaf` rows, or when no valid split exists; a split is valid only if both children get `≥ min_samples_leaf` rows.

The tests compare the fingerprint and `predict_proba` with scikit-learn's on the chapter-style data below, at depths 2 and 3 and with
`min_samples_leaf=5` (settings where the best split was measured to be unique on these seeds).

<details><summary>The test data and scikit-learn's fingerprint</summary>

```python
def cls_data(seed, n=400):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 5))
    y = ((X[:, 0] + X[:, 1] ** 2 - X[:, 2] * X[:, 3] + r.normal(0, 0.5, n)) > 0.8).astype(int)
    return X, y
def sk_preorder(t, i=0):
    """(feature, threshold) of every split node of a fitted sklearn tree_, in pre-order."""
    if t.children_left[i] == -1:
        return []
    return [(int(t.feature[i]), round(float(t.threshold[i]), 6))] + sk_preorder(t, t.children_left[i]) + sk_preorder(t, t.children_right[i])
```

</details>

## Example

The chapter's depth-3 tree on its synthetic data starts with the splits `[(0, 0.247993), (1, -0.863531), (1, -1.486939), ...]`.
