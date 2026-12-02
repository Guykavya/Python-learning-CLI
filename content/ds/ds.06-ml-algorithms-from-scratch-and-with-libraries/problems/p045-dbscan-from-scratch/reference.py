import numpy as np


def dbscan_scratch(X, eps, min_samples):
    X = np.asarray(X, float)
    d2 = np.maximum((X ** 2).sum(1)[:, None] - 2 * X @ X.T + (X ** 2).sum(1)[None, :], 0)
    neigh = [np.flatnonzero(row <= eps * eps) for row in d2]
    core = np.array([len(nb) >= min_samples for nb in neigh])
    labels = np.full(len(X), -1)
    label = 0
    for i in range(len(X)):
        if labels[i] != -1 or not core[i]:
            continue
        stack = [i]
        while stack:
            p = stack.pop()
            if labels[p] == -1:
                labels[p] = label
                if core[p]:
                    stack.extend(v for v in neigh[p] if labels[v] == -1)
        label += 1
    return labels, core
