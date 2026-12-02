## The bugs

1. `z = np.repeat(B[:1], m, axis=0)` starts **every** walk from the first background row. The estimate then explains `x` against one borrower, not against the background average. Fix: `z = B[r.integers(len(B), size=m)]`.
2. `perms = np.tile(r.permutation(d), (m, 1))` reuses **one** ordering for all walks, so a feature always gets the same marginal contribution (for an interaction, the credit goes to whichever feature comes last). Fix: `perms = np.argsort(r.random((m, d)), axis=1)`.

## Code

```python
import numpy as np


def shapley_sampling(f, x, background, m=2000, seed=0):
    r = np.random.default_rng(seed)
    x, B = np.asarray(x, dtype=float), np.asarray(background, dtype=float)
    d = len(x)
    z = B[r.integers(len(B), size=m)]                        # one random background row per walk
    perms = np.argsort(r.random((m, d)), axis=1)             # a fresh random order per walk
    pts = np.repeat(z[:, None, :], d + 1, axis=1)
    for k in range(1, d + 1):
        for j in range(k):
            pts[np.arange(m), k, perms[:, j]] = x[perms[:, j]]
    vals = np.asarray(f(pts.reshape(-1, d))).reshape(m, d + 1)
    contrib = vals[:, 1:] - vals[:, :-1]
    phi = np.zeros(d)
    np.add.at(phi, perms.ravel(), contrib.ravel())
    return phi / m
```

## Cost

`m · (d + 1)` model evaluations, against `2^d · rows` for exact enumeration.

## Another way

The chapter's measurements (10 features, exact = 102,400 evaluations): 50 walks give a mean largest error of 0.152, 200 give 0.056, 1,000 give 0.024 and 5,000 give 0.009 (log-odds): the error falls like `1/√m`. For tree models use TreeSHAP (exact and fast); for neural networks, sampling or gradient-based variants. **Bugs like these do not crash**: the output looks plausible, which is why explanation code needs tests against an exact oracle on small cases.
