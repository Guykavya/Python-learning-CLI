import numpy as np


def paired(pa, pb, y, n_boot=2000, seed=0):
    """Paired comparison of two models' predictions on the same examples."""
    pa, pb, y = np.asarray(pa), np.asarray(pb), np.asarray(y)
    ca, cb = pa == y, pb == y
    b, c = int((ca & ~cb).sum()), int((~ca & cb).sum())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(y), (n_boot, len(y)))
    diffs = ca[idx].mean(1) - cb[idx].mean(1)
    return {"diff": float(ca.mean() - cb.mean()), "only_A": b, "only_B": c,
            "ci": (float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5)))}
