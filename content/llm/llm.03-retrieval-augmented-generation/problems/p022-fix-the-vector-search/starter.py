import numpy as np


def search(vectors, query, k=3, allowed=None):
    sims = np.asarray(vectors, dtype=float) @ np.asarray(query, dtype=float)
    order = np.argsort(sims, kind="stable")[:k]
    hits = [(int(i), float(sims[i])) for i in order]
    if allowed is not None:
        hits = [(i, s) for i, s in hits if allowed[i]]
    return hits
