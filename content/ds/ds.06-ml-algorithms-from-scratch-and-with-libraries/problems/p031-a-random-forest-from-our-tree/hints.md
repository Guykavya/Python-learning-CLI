## Hint 1

Three random things happen, all from one generator: the bootstrap indices, the seed of each tree, and (inside the tree) the feature subsets.
How do you record which rows a tree never saw?

## Hint 2

```text
r = default_rng(seed); mf = int(sqrt(d)) if "sqrt"
for each tree:
    boot = r.integers(0, n, n); oob = ones(n, bool); oob[boot] = False
    tree = make_tree(mf, int(r.integers(2**31))).fit(X[boot], y[boot])
tree proba -> zeros((m, K)); full[:, searchsorted(classes_, tree.classes_)] = tree.predict_proba(X)
oob: sum the full probas over the trees where the row was oob; accuracy over rows seen at least once
```
