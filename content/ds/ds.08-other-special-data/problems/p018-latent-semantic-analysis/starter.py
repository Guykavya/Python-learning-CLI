import numpy as np
from sklearn.decomposition import TruncatedSVD


def lsa(X, k, seed=0):
    return np.zeros((X.shape[0], k))
