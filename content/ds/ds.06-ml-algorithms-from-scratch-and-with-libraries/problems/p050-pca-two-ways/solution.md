## Approach

The SVD of the centred data gives the components directly and is numerically safer than forming the covariance matrix. The only details that
decide an exact match are centring, `n − 1`, the total variance in the ratio, and the sign convention.

## Code

```python
import numpy as np


class PCAScratch:
    def __init__(self, n_components):
        self.n_components = n_components

    def fit(self, X):
        X = np.asarray(X, float)
        self.mean_ = X.mean(0)
        _, S, Vt = np.linalg.svd(X - self.mean_, full_matrices=False)
        signs = np.sign(Vt[np.arange(len(Vt)), np.argmax(np.abs(Vt), axis=1)])
        Vt = Vt * signs[:, None]
        var = S ** 2 / (len(X) - 1)
        k = self.n_components
        self.components_ = Vt[:k]
        self.explained_variance_ = var[:k]
        self.explained_variance_ratio_ = (var / var.sum())[:k]
        return self

    def transform(self, X):
        return (np.asarray(X, float) - self.mean_) @ self.components_.T


def eigen_variances(X, k):
    X = np.asarray(X, float)
    return np.sort(np.linalg.eigvalsh(np.cov(X, rowvar=False)))[::-1][:k]
```

## Cost

The thin SVD of an `n × d` matrix costs `O(n·d²)`. For a few components of a large matrix, randomised SVD (`svd_solver="randomized"`) is much
faster.

## Another way

The eigen route squares the condition number (like the normal equations in p002), so tiny variances lose digits; for the leading
components both routes agree to about 1e-13 on the digits (chapter section 11.2).
