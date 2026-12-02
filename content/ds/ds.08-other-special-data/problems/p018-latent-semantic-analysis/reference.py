import numpy as np
from sklearn.decomposition import TruncatedSVD


def lsa(X, k, seed=0):
    Z = TruncatedSVD(n_components=k, random_state=seed).fit_transform(X)
    norms = np.linalg.norm(Z, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return Z / norms
