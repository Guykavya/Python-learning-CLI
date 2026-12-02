# KNN classifier

Chapter section 4.2. Write a k-nearest-neighbours classifier that gives the **same** answers as
`KNeighborsClassifier(n_neighbors=k, algorithm="brute")`.

`KNN(k=5)` with:

- `fit(X, y)`: store the data and `classes_ = np.unique(y)`; return `self`.
- `predict_proba(X)`: for each row, find the `k` training rows with the smallest squared distance (use `np.argsort(..., kind="stable")`);
  the probability of class `c` is the share of those `k` neighbours with label `c`. Columns follow `classes_`.
- `predict(X)`: the class with the largest probability. On a **tied vote** (possible with even `k`), scikit-learn picks the class that
  comes **first in `classes_`**; `np.argmax` does exactly that.

You may copy your `pairwise_sq_dist` from p013 into the file. Labels may be strings.

## Example

```text
X = [[0], [1], [2], [10]], y = ["a", "a", "b", "b"]
KNN(3).fit(X, y).predict_proba([[1.2]])   ->  [[2/3, 1/3]]      neighbours 1, 2, 0 (distances 0.04, 0.64, 1.44)
KNN(2).fit(X, y).predict([[1.6]])         ->  ["a"]            neighbours 2 and 1: one vote each, the tie goes to "a"
```
