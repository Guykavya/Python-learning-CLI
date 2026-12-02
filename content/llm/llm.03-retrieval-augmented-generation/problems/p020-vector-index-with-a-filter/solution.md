## Approach

Brute force is exact and, for tens of thousands of chunks, fast enough: one matrix-vector product. The filter is part of the ranking (a similarity of `−inf`), which is what makes "filter then rank" correct; filtering after cutting to `k` silently returns fewer or worse results (problem p022).

## Code

```python
import numpy as np


def _normalise(m: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(m, axis=-1, keepdims=True)
    return m / np.where(norms == 0, 1, norms)


class VectorIndex:
    """Brute-force nearest-neighbour search: cosine similarity of the query against every stored vector."""

    def __init__(self, vectors: np.ndarray):
        self.vectors = _normalise(np.asarray(vectors, dtype=float))

    def search(self, query_vec: np.ndarray, k: int = 10, allowed: np.ndarray | None = None) -> list[tuple[int, float]]:
        sims = self.vectors @ _normalise(np.asarray(query_vec, dtype=float))
        if allowed is not None:
            sims = np.where(allowed, sims, -np.inf)                 # a metadata filter removes candidates BEFORE ranking
        order = np.argsort(-sims, kind="stable")[:k]
        return [(int(i), float(sims[i])) for i in order if np.isfinite(sims[i])]
```

## Cost

`O(n · dim)` per query.

## Another way

For millions of vectors use an approximate index (HNSW, IVF) in a vector database (chapter section 5.4); they trade a little recall for speed, and filtering inside them needs care for the same reason as here.
