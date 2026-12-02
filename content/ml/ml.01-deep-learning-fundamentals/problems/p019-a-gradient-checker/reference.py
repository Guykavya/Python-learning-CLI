import numpy as np


def grad_check(f, params, eps=1e-6):
    _, grads = f()
    worst = 0.0
    for p, g in zip(params, grads):
        for idx in np.ndindex(p.shape):
            old = p[idx]
            p[idx] = old + eps
            lp = f()[0]
            p[idx] = old - eps
            lm = f()[0]
            p[idx] = old                                   # exact restore
            num = (lp - lm) / (2 * eps)
            a = g[idx]
            rel = abs(a - num) / max(abs(a) + abs(num), 1e-12)
            worst = max(worst, float(rel))
    return worst
