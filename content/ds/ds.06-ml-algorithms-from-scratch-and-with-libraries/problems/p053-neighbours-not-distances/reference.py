import numpy as np


def knn_indices(Z, k):
    Z = np.asarray(Z, float)
    d2 = np.maximum((Z ** 2).sum(1)[:, None] - 2 * Z @ Z.T + (Z ** 2).sum(1)[None, :], 0)
    np.fill_diagonal(d2, np.inf)
    return np.argsort(d2, axis=1, kind="stable")[:, :k]


def neighbour_preservation(X, Y, k):
    a, b = knn_indices(X, k), knn_indices(Y, k)
    return float(np.mean([len(set(a[i]) & set(b[i])) / k for i in range(len(a))]))


def gap_ratio(Y, groups):
    Y, groups = np.asarray(Y, float), np.asarray(groups)
    c = {g: Y[groups == g].mean(0) for g in "ABC"}
    return float(np.linalg.norm(c["A"] - c["B"]) / np.linalg.norm(c["A"] - c["C"]))
