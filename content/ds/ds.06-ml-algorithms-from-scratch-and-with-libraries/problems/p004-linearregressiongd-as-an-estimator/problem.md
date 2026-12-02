# `LinearRegressionGD` as an estimator

Chapter sections 2.5 and 13.2. Turn gradient descent into a class that scikit-learn accepts anywhere a regressor is accepted:
`cross_val_score`, `Pipeline`, `clone`, `GridSearchCV`.

`LinearRegressionGD(learning_rate=0.1, max_iter=100000, tol=1e-10)`:

- `__init__` only stores the three arguments under the same names (ds.05's estimator contract).
- `fit(X, y)` standardises internally, runs gradient descent with the stopping rule on the gradient size, sets `coef_` (shape `(d,)`),
  `intercept_` (float) and `n_iter_` in **original units**, and returns `self`.
- `predict(X)` returns `X @ coef_ + intercept_`.
- Inherit from `RegressorMixin` and `BaseEstimator` (in that order) so that `score` (R²), `get_params` and `clone` come for free.

The tests match `LinearRegression` to 1e-6 on several seeds and run your class inside `cross_val_score`.

## Example

```text
m = LinearRegressionGD().fit(X, y)
m.coef_, m.intercept_          ->  equal to LinearRegression().fit(X, y)'s, to 1e-6
cross_val_score(LinearRegressionGD(), X, y, cv=5)   ->  the same five R² values as with LinearRegression()
```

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
