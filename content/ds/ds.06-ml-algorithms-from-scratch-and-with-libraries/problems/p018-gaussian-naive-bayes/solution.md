## Approach

Fitting is counting: means, variances and shares per class. The work is in being faithful to scikit-learn's small details (the variance
divides by `n`; the smoothing is relative to the largest variance of any column) and in staying in log space.

## Code

```python
import numpy as np
from scipy import special


class GaussianNBScratch:
    def __init__(self, var_smoothing=1e-9):
        self.var_smoothing = var_smoothing

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y)
        self.classes_ = np.unique(y)
        eps = self.var_smoothing * np.var(X, axis=0).max()
        self.theta_ = np.array([X[y == c].mean(0) for c in self.classes_])
        self.var_ = np.array([X[y == c].var(0) for c in self.classes_]) + eps
        self.class_prior_ = np.array([np.mean(y == c) for c in self.classes_])
        return self

    def _joint_log_likelihood(self, X):
        X = np.asarray(X, float)
        ll = (-0.5 * np.sum(np.log(2 * np.pi * self.var_), axis=1)[None, :]
              - 0.5 * (((X[:, None, :] - self.theta_[None]) ** 2) / self.var_[None]).sum(2))
        return ll + np.log(self.class_prior_)

    def predict_proba(self, X):
        jll = self._joint_log_likelihood(X)
        return np.exp(jll - special.logsumexp(jll, axis=1, keepdims=True))

    def predict(self, X):
        return self.classes_[np.argmax(self._joint_log_likelihood(X), axis=1)]
```

## Cost

One pass to fit (`O(n·d)`); prediction `O(n·K·d)`.

## Another way

`scipy.stats.norm.logpdf(X[:, None, :], theta_, np.sqrt(var_)).sum(2)` computes the same log-likelihoods with a library function. The
smoothing exists so that a feature that is constant within a class (variance 0) does not divide by zero.
