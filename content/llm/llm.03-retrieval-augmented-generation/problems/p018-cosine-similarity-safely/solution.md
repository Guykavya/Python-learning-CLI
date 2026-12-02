## Approach

Normalise once, and every similarity becomes a dot product (and a whole batch a matrix product). The zero-vector guard matters in practice: a chunk or a query with no known words embeds to zeros, and one `nan` would poison every ranking it touches.

## Code

```python
import numpy as np


def normalise(m):
    m = np.asarray(m, dtype=float)
    norms = np.linalg.norm(m, axis=-1, keepdims=True)
    return m / np.where(norms == 0, 1, norms)


def cosine(a, b):
    return float(normalise(a) @ normalise(b))
```

## Cost

`O(rows · dim)`.

## Another way

`sklearn.metrics.pairwise.cosine_similarity` does the same with the same zero handling. Vector databases usually store normalised vectors and use the inner product.
