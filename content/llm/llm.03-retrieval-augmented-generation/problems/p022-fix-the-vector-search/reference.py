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
