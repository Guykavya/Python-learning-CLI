# Logistic regression estimator class

Chapter sections 3.3 and 13.2. Turn the Newton solver of p010 into a scikit-learn classifier.

`LogisticRegressionNewton(C=1.0, max_iter=50, tol=1e-10)`, inheriting `ClassifierMixin` then `BaseEstimator`:

- `fit(X, y)`: `classes_ = np.unique(y)`; exactly two classes are required (otherwise `ValueError`); the first class is coded 0, the second 1.
  Newton's method on `½‖w‖² + C·Σ logloss` (intercept not penalised), stopping when `max|∇| < tol`. Sets `coef_` with shape `(1, d)`,
  `intercept_` with shape `(1,)` (the same shapes as scikit-learn) and `n_iter_`. Returns `self`.
- `decision_function(X)`: `X @ coef_[0] + intercept_[0]`.
- `predict_proba(X)`: two columns, `[1 − p, p]`.
- `predict(X)`: `classes_[1]` where the decision function is positive, else `classes_[0]`.

The tests match `LogisticRegression(C=C, tol=1e-12, max_iter=10000)` for `C` in {0.1, 1, 10} on three datasets (weights to 1e-6,
probabilities to 1e-7), and use the class in `cross_val_score` with string labels.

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
