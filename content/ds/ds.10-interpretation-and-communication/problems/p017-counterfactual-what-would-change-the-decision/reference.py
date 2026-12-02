import itertools

import numpy as np


def counterfactual(predict_proba, x, names, actionable, cutoff, scale, steps=11, max_features=3):
    x = np.asarray(x, dtype=float)
    p0 = float(predict_proba(x[None, :])[0])
    if p0 < cutoff:
        return p0, None
    cands = [n for n in actionable if n in names]
    grids = {n: np.linspace(x[names.index(n)], min(x[names.index(n)], actionable[n]), steps)[1:] for n in cands}
    for k in range(1, max_features + 1):
        best = None
        for combo in itertools.combinations(cands, k):
            for vals in itertools.product(*[grids[c] for c in combo]):
                z = x.copy()
                for c, v in zip(combo, vals):
                    z[names.index(c)] = v
                p = float(predict_proba(z[None, :])[0])
                if p < cutoff:
                    cost = sum(abs(z[names.index(c)] - x[names.index(c)]) / scale[names.index(c)] for c in combo)
                    if best is None or cost < best[0]:
                        best = (cost, {c: (x[names.index(c)], z[names.index(c)]) for c in combo}, p)
        if best is not None:
            return p0, best
    return p0, None
