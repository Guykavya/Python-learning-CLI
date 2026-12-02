import numpy as np


def _sq_dist(A, B):
    return np.maximum((A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :], 0)


def kmeans_lloyd(X, init_centres, max_iter=300):
    X = np.asarray(X, float)
    C = np.array(init_centres, dtype=float, copy=True)
    n_iter = 0
    for n_iter in range(1, max_iter + 1):
        labels = np.argmin(_sq_dist(X, C), axis=1)
        new_C = np.array([X[labels == k].mean(0) if np.any(labels == k) else C[k] for k in range(len(C))])
        if np.array_equal(new_C, C):
            break
        C = new_C
    inertia = float(((X - C[labels]) ** 2).sum())
    return labels, C, inertia, n_iter
