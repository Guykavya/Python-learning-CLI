import numpy as np


def shapley_sampling(f, x, background, m=2000, seed=0):
    r = np.random.default_rng(seed)
    x, B = np.asarray(x, dtype=float), np.asarray(background, dtype=float)
    d = len(x)
    z = np.repeat(B[:1], m, axis=0)                          # the starting row of every walk
    perms = np.tile(r.permutation(d), (m, 1))                # the order in which features are revealed, per walk
    pts = np.repeat(z[:, None, :], d + 1, axis=1)            # (m, d+1, d): point k has the first k features (in order) set to x's values
    for k in range(1, d + 1):
        for j in range(k):
            pts[np.arange(m), k, perms[:, j]] = x[perms[:, j]]
    vals = np.asarray(f(pts.reshape(-1, d))).reshape(m, d + 1)
    contrib = vals[:, 1:] - vals[:, :-1]
    phi = np.zeros(d)
    np.add.at(phi, perms.ravel(), contrib.ravel())
    return phi / m
