# A random forest from our tree

Chapter sections 7.2 and 7.3. Build a random forest around any tree you are given.

`ForestScratch(n_trees=25, max_features="sqrt", seed=0, make_tree=None)`. `make_tree(max_features, seed)` is a function, passed in, that
returns a new **unfitted** tree with `fit`, `predict_proba` and `classes_`; at each split the tree looks at only `max_features` random
features. (Your tree from p025 would need that option; the tests pass scikit-learn's `DecisionTreeClassifier` through this function.)

- `fit(X, y)`: `r = np.random.default_rng(seed)`; `mf = int(np.sqrt(d))` when `max_features == "sqrt"`, else the number given. For each
  tree: `boot = r.integers(0, n, n)` (a bootstrap sample), remember the out-of-bag rows, then
  `make_tree(mf, int(r.integers(2**31)))` fitted on `X[boot], y[boot]`. Set `classes_`. Return `self`.
- `predict_proba(X)`: the **average** of the trees' `predict_proba`. A bootstrap may miss a rare class, so a tree's columns can be fewer
  than the forest's: place them in the right columns using the tree's own `classes_`.
- `predict(X)`: the class with the largest average probability.
- `oob_score(X, y)`: for each training row, average the probabilities of the trees for which the row was out of bag; return the accuracy over
  the rows that were out of bag for at least one tree.

The tests compare accuracy with `RandomForestClassifier(n_estimators=25)` **statistically**: averaged over 3 seeds within 0.03 (measured while
writing this problem: ours 0.947, scikit-learn 0.940 on the cancer test split).

## Example

```text
f = ForestScratch(25, seed=0, make_tree=lambda mf, s: DecisionTreeClassifier(max_features=mf, random_state=s)).fit(X_tr, y_tr)
f.predict_proba(X_te)[:3]     ->  rows of averaged class shares, each summing to 1
```
