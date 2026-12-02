import numpy as np


class VectorIndex:
    def __init__(self, vectors):
        self.vectors = np.asarray(vectors, dtype=float)

    def search(self, query_vec, k=10, allowed=None):
        sims = self.vectors @ np.asarray(query_vec, dtype=float)
        order = np.argsort(-sims)[:k]
        return [(int(i), float(sims[i])) for i in order]
