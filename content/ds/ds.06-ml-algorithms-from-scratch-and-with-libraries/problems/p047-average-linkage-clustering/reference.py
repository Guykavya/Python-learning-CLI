import numpy as np


def agglomerative_average(X):
    X = np.asarray(X, float)
    n = len(X)
    D = np.sqrt(np.maximum((X ** 2).sum(1)[:, None] - 2 * X @ X.T + (X ** 2).sum(1)[None, :], 0))
    dist = {(i, j): D[i, j] for i in range(n) for j in range(i + 1, n)}
    size = {i: 1 for i in range(n)}
    active = list(range(n))

    def d(a, b):
        return dist[(a, b)] if a < b else dist[(b, a)]

    rows = []
    for new in range(n, 2 * n - 1):
        a, b = min(((a, b) for i, a in enumerate(active) for b in active[i + 1:]), key=lambda ab: d(*ab))
        a, b = min(a, b), max(a, b)
        h = d(a, b)
        for c in active:
            if c not in (a, b):
                dist[(c, new)] = (size[a] * d(a, c) + size[b] * d(b, c)) / (size[a] + size[b])
        size[new] = size[a] + size[b]
        rows.append([a, b, h, size[new]])
        active = [c for c in active if c not in (a, b)] + [new]
    return np.array(rows, dtype=float)


def cut(merges, n, k):
    members = {i: [i] for i in range(n)}
    for i, (a, b, _, _) in enumerate(merges[: len(merges) - (k - 1)]):
        members[n + i] = members.pop(int(a)) + members.pop(int(b))
    labels = np.empty(n, dtype=int)
    for lbl, pts in enumerate(members.values()):
        labels[pts] = lbl
    return labels
