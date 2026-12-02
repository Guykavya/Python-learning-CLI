## Approach

`validate_data` converts the input to a float array, rejects NaN/inf and records `n_features_in_` (and `feature_names_in_` for DataFrames); with `reset=False` it checks that the width matches. `check_is_fitted` raises `NotFittedError` before `fit`. The quantiles are stored with trailing underscores.

## Code

```python
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.utils.validation import _check_feature_names_in, check_is_fitted, validate_data


class QuantileClipper(TransformerMixin, BaseEstimator):
    def __init__(self, lower=0.01, upper=0.99):
        self.lower = lower
        self.upper = upper

    def fit(self, X, y=None):
        X = validate_data(self, X, dtype="numeric")
        self.low_ = np.quantile(X, self.lower, axis=0)
        self.high_ = np.quantile(X, self.upper, axis=0)
        return self

    def transform(self, X):
        check_is_fitted(self)
        X = validate_data(self, X, dtype="numeric", reset=False)
        return np.clip(X, self.low_, self.high_)

    def get_feature_names_out(self, input_features=None):
        return _check_feature_names_in(self, input_features)
```

## Cost

`fit`: a sort-based quantile per column; `transform`: one clip.

## Another way

Run the whole battery with `check_estimator(QuantileClipper())` (about 45 checks). The chapter shows that its two `check_estimators_pickle` failures only happen when the class lives in a notebook, not in a module.
