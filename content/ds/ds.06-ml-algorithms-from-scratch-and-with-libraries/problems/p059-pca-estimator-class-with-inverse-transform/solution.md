## Approach

The components are orthonormal, so `X_c = Z_all Vᵀ` splits the centred data into a kept part and a dropped part at right angles to each
other. The reconstruction keeps the first part exactly; its squared error is the squared length of the dropped part, which is
`(n − 1) × (sum of the dropped variances)`. The identity is a strong test: it fails for any mistake in centring, signs or scaling.

## Code

```python
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin


class PCA(TransformerMixin, BaseEstimator):
    """PCA by SVD, scikit-learn's sign rule; n_components may be an int or a variance share in (0, 1)."""

    def __init__(self, n_components=2):
        self.n_components = n_components

    def fit(self, X, y=None):
        X = np.asarray(X, float)
        self.mean_ = X.mean(0)
        _, S, Vt = np.linalg.svd(X - self.mean_, full_matrices=False)
        Vt = Vt * np.sign(Vt[np.arange(len(Vt)), np.argmax(np.abs(Vt), axis=1)])[:, None]
        var = S ** 2 / (len(X) - 1)
        ratio = var / var.sum()
        if isinstance(self.n_components, float) and 0 < self.n_components < 1:
            k = int(np.searchsorted(np.cumsum(ratio), self.n_components, side="right") + 1)
        else:
            k = int(self.n_components)
        self.n_components_ = k
        self.components_ = Vt[:k]
        self.explained_variance_ = var[:k]
        self.explained_variance_ratio_ = ratio[:k]
        self.all_variances_ = var
        return self

    def transform(self, X):
        return (np.asarray(X, float) - self.mean_) @ self.components_.T

    def inverse_transform(self, Z):
        return np.asarray(Z, float) @ self.components_ + self.mean_
```

## Cost

One thin SVD, `O(n·d²)`.

## Another way

`PCA(whiten=True)` additionally divides each component score by its standard deviation, so every output column has variance 1; useful
before distance-based models, but `inverse_transform` must then multiply back.
