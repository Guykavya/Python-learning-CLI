# Gaussian Naive Bayes

Chapter section 5.2. Write `GaussianNBScratch(var_smoothing=1e-9)` that matches `sklearn.naive_bayes.GaussianNB` to 1e-9.

`fit(X, y)` sets:

- `classes_ = np.unique(y)`;
- `theta_`: per-class feature means, shape `(K, d)`;
- `var_`: per-class feature variances (divide by `n`, not `n − 1`) **plus** `eps = var_smoothing × (largest variance of any column over all rows)`;
- `class_prior_`: the share of each class;

and returns `self`. Then:

- `_joint_log_likelihood(X)`, shape `(n, K)`: `log prior − ½ Σ_j log(2π var) − ½ Σ_j (x_j − θ)² / var`;
- `predict_proba(X)`: normalise with `scipy.special.logsumexp` (subtract it, then `exp`), never with `exp` first;
- `predict(X)`: the class with the largest joint log-likelihood.

## Example

```text
X = [[0.0], [2.0], [10.0], [12.0]], y = [0, 0, 1, 1]
theta_ = [[1.0], [11.0]];  var_ = [[1.0 + eps], [1.0 + eps]] with eps = 1e-9 · var([0, 2, 10, 12]) = 1e-9 · 26
predict([[3.0]]) -> [0]
```
