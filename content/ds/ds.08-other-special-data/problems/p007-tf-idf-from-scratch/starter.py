import numpy as np
from scipy import sparse


def tfidf_scratch(count_matrix, smooth=True, sublinear=False):
    X = sparse.csr_matrix(count_matrix, dtype=float)
    return X, np.ones(X.shape[1])
