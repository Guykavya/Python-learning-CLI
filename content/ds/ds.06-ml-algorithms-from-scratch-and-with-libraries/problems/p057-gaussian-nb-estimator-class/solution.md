## Approach

The algorithm is p018's. The class adds the contract: arguments stored in `__init__`, learned attributes with `_`, the mixins for `score`
and parameter handling, and two guards that turn silent nonsense into clear errors.

## Code

```python
import numpy as np
from scipy import special
from sklearn.base import BaseEstimator, ClassifierMixin, ClusterMixin, RegressorMixin, TransformerMixin
from sklearn.utils.validation import check_is_fitted


class GaussianNB(ClassifierMixin, BaseEstimator):
    """Gaussian Naive Bayes with scikit-learn's variance smoothing."""

    def __init__(self, var_smoothing=1e-9):
        self.var_smoothing = var_smoothing

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y)
        self.classes_ = np.unique(y)
        self.n_features_in_ = X.shape[1]
        eps = self.var_smoothing * np.var(X, axis=0).max()
        self.theta_ = np.array([X[y == c].mean(0) for c in self.classes_])
        self.var_ = np.array([X[y == c].var(0) for c in self.classes_]) + eps
        self.class_prior_ = np.array([np.mean(y == c) for c in self.classes_])
        return self

    def _jll(self, X):
        check_is_fitted(self, "theta_")
        X = np.asarray(X, float)
        if X.ndim != 2 or X.shape[1] != self.n_features_in_:
            raise ValueError(f"X has {X.shape[-1]} features, but GaussianNB was fitted with {self.n_features_in_}")
        return (np.log(self.class_prior_) - 0.5 * np.sum(np.log(2 * np.pi * self.var_), axis=1)
                - 0.5 * (((X[:, None, :] - self.theta_) ** 2) / self.var_).sum(2))

    def predict_proba(self, X):
        j = self._jll(X)
        return np.exp(j - special.logsumexp(j, axis=1, keepdims=True))

    def predict(self, X):
        jll = self._jll(X)                      # checks first: self.classes_ does not exist before fit
        return self.classes_[np.argmax(jll, axis=1)]
```

## Cost

As p018.

## Another way

`sklearn.utils.validation.validate_data(self, X, reset=False)` (ds.05) does the column check, NaN check and dtype conversion in one call and
also remembers `feature_names_in_` for DataFrames.
