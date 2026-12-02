## Approach

The dual SVM uses the data only through dot products. Replacing them by `K(a, b) = exp(−γ‖a − b‖²)` is a dot product in a hidden, very
large feature space; a straight line there looks like a closed curve here, which is what the two circles need.

## Code

```python
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


def circle_classifier():
    return make_pipeline(StandardScaler(), SVC(kernel="rbf"))


def rbf_kernel_matrix(A, B, gamma):
    A, B = np.asarray(A, float), np.asarray(B, float)
    d2 = (A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :]
    return np.exp(-gamma * np.maximum(d2, 0))
```

## Cost

The kernel matrix of `n` training rows is `n × n`: kernel SVMs scale between `n²` and `n³`, fine for thousands of rows, painful for millions.

## Another way

Add the feature `x₁² + x₂²` (the squared radius) and a **linear** SVM separates the circles perfectly. The kernel finds such a feature
without being told; a hand-made feature is cheaper when you know it. `γ` and `C` should be tuned together on a log grid (chapter section 9.5).
