# Obey the estimator contract

Chapter section 6.4. Write `QuantileClipper(lower=0.01, upper=0.99)`: a transformer that learns, **per column**, the `lower` and `upper` quantiles of the training data and **clips** every value to that range. It should pass scikit-learn's own contract checks.

Rules (the four from the chapter):

1. `__init__` stores `lower` and `upper` under the same names and does nothing else.
2. `fit(X, y=None)` learns `low_` and `high_` (one number per column, `np.quantile` along `axis=0`) and returns `self`.
3. `transform(X)` clips with the learned numbers; it raises `NotFittedError` if `fit` was not called and `ValueError` if the table has a different number of columns than in `fit`.
4. `get_feature_names_out` exists.

Use these helpers (they do the boring checks for you): inside `fit`, `X = validate_data(self, X, dtype="numeric")`; inside `transform`, `check_is_fitted(self)` and `X = validate_data(self, X, dtype="numeric", reset=False)`; for the names `sklearn.utils.validation._check_feature_names_in(self, input_features)`. Both come from `sklearn.utils.validation`. Inherit `TransformerMixin` first, then `BaseEstimator`.

## Example

```text
fit on [[1], [2], [3], [100]] with lower=0, upper=0.75
low_ = [1.0]   high_ = [27.25]       transform [[500], [-5], [2]]  ->  [[27.25], [1.0], [2.0]]
```
