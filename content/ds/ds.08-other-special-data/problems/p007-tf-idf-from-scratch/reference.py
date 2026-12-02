import numpy as np
from scipy import sparse


def tfidf_scratch(count_matrix, smooth=True, sublinear=False):
    X = sparse.csr_matrix(count_matrix, dtype=float, copy=True)
    N = X.shape[0]
    df = np.asarray((X > 0).sum(axis=0)).ravel()
    idf = np.log((1 + N) / (1 + df)) + 1 if smooth else np.log(N / df) + 1
    if sublinear:
        X.data = 1 + np.log(X.data)
    X = X.multiply(idf).tocsr()
    norms = np.sqrt(np.asarray(X.multiply(X).sum(axis=1)).ravel())
    norms[norms == 0] = 1.0
    return (sparse.diags(1 / norms) @ X).tocsr(), idf
