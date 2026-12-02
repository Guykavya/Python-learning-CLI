## Approach

A grid search over the actionable features, **smallest number of features first**, then **cheapest** among the valid candidates. Fewer changed features is a better explanation than many small changes; the cost in standard-deviation units makes changes to different features comparable.

## Code

```python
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
```

## Cost

`Σ_k C(n, k) · (steps − 1)^k` model calls: about 4,000 for 4 actionable features, 3 at a time, with 11 steps; keep `max_features` small, or call the model on many candidates at once.

## Another way

The chapter's results for three declined borrowers: one change was enough each time (utilisation 0.79 → 0.34 for borrower 18, 0.75 → 0.68 for borrower 29, 0.74 → 0.54 for borrower 35). The traps: the advice is **not causal** (the model says lower utilisation lowers the score, not that it will make the borrower repay), may be **implausible**, is **not stable** under retraining, and can be **gamed** when it is published. Recourse methods with constraints (DiCE) and robustness checks are the research frontier.
