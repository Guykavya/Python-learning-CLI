## Approach

The Shapley value is the **fair share** of the prediction's distance from the base value: the average marginal contribution of a feature over every possible order in which features could be "revealed". Revealing a feature means replacing the background's value by `x`'s value. Because `v(∅)` and `v(all)` are the average background prediction and `f(x)`, the values add up to `f(x) − base` (efficiency) by construction.

## Code

```python
import math

import numpy as np


def shapley_exact(f, x, background):
    x, B = np.asarray(x, dtype=float), np.asarray(background, dtype=float)
    d = len(x)
    M = 1 << d
    subsets = np.arange(M)
    mask = ((subsets[:, None] >> np.arange(d)) & 1).astype(bool)             # True = the feature keeps x's value
    Z = np.where(mask[:, None, :], x[None, None, :], B[None, :, :])           # (M, rows, d)
    v = np.asarray(f(Z.reshape(-1, d))).reshape(M, len(B)).mean(axis=1)       # v(S) for every coalition
    size = mask.sum(axis=1)
    w = np.array([math.factorial(s) * math.factorial(d - s - 1) / math.factorial(d) for s in range(d)])
    phi = np.zeros(d)
    for i in range(d):
        without = subsets[~mask[:, i]]
        phi[i] = np.sum(w[size[without]] * (v[without | (1 << i)] - v[without]))
    return phi, float(v[0]), float(v[M - 1])
```

## Cost

`2^d` coalitions times the background size model evaluations: fine for `d ≤ 10` (the chapter's 10 features and 100 background rows are 102,400 evaluations), impossible for 40 features (use sampling, p012, or TreeSHAP for trees).

## Another way

Average over all `d!` orderings directly (the tests' oracle): the same numbers, slower. For tree ensembles the library `shap` computes exact values in polynomial time from the tree structure; for linear models there is a closed form (p011). Remember what is being computed: *interventional* Shapley values for **this** model and **this** background; change the background and the answer changes (problem p014).
