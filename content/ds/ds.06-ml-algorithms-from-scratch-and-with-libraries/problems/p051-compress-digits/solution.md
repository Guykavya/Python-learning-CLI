## Approach

PCA keeps the best `k`-dimensional linear summary in the squared-error sense, so the error can only fall as `k` grows, and the
cumulative explained variance tells you in advance how much of the total you keep.

## Code

```python
import numpy as np
from sklearn.decomposition import PCA


def components_for_variance(X, threshold):
    ratios = PCA(svd_solver="full").fit(X).explained_variance_ratio_
    return int(np.searchsorted(np.cumsum(ratios), threshold, side="right") + 1)


def reconstruction_rmse(X, k):
    p = PCA(k, svd_solver="full").fit(X)
    rec = p.inverse_transform(p.transform(X))
    return float(np.sqrt(np.mean((rec - X) ** 2)))
```

## Cost

One SVD per call.

## Another way

`PCA(0.95)` chooses `k` for you (`n_components_`). The relation between the two functions is exact: the mean squared reconstruction error
times `n/(n − 1)` equals the sum of the dropped variances divided by `d` (problem p059 tests this).
