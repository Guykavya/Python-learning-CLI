## The bugs

1. **No normalisation**: the raw dot product grows with the vector's length, so long chunks (many words, large TF-IDF or count vectors) beat short precise ones. Cosine compares direction only.
2. **Ascending sort**: `np.argsort(sims)` puts the smallest similarities first; the "top k" were the worst k.
3. **Filter after top-k**: cutting to `k` first and filtering afterwards drops allowed results that were just outside the unfiltered top `k`; with a selective filter the search returns nothing even though matches exist.

## Code

```python
import numpy as np


def _normalise(m):
    norms = np.linalg.norm(m, axis=-1, keepdims=True)
    return m / np.where(norms == 0, 1, norms)


def search(vectors, query, k=3, allowed=None):
    sims = _normalise(np.asarray(vectors, dtype=float)) @ _normalise(np.asarray(query, dtype=float))
    if allowed is not None:
        sims = np.where(allowed, sims, -np.inf)
    order = np.argsort(-sims, kind="stable")[:k]
    return [(int(i), float(sims[i])) for i in order if np.isfinite(sims[i])]
```

## Cost

`O(n · dim)`.

## Another way

All three bugs survive a demo with one or two queries. Tests against a brute-force sort on random data (as in p020) catch them at once: always keep a slow, obviously correct version to compare with.
