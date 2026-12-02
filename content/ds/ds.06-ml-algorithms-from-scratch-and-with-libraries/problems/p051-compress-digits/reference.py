import numpy as np
from sklearn.decomposition import PCA


def components_for_variance(X, threshold):
    ratios = PCA(svd_solver="full").fit(X).explained_variance_ratio_
    return int(np.searchsorted(np.cumsum(ratios), threshold, side="right") + 1)


def reconstruction_rmse(X, k):
    p = PCA(k, svd_solver="full").fit(X)
    rec = p.inverse_transform(p.transform(X))
    return float(np.sqrt(np.mean((rec - X) ** 2)))
