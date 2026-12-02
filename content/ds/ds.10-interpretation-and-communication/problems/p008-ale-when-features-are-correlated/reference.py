import numpy as np
import pandas as pd


def ale_1d(model, X, feature, n_bins=10, predict=lambda m, d: m.predict_proba(d)[:, 1]):
    x = X[feature].to_numpy()
    edges = np.unique(np.quantile(x, np.linspace(0, 1, n_bins + 1)))
    idx = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, len(edges) - 2)
    counts = np.bincount(idx, minlength=len(edges) - 1)
    effects = np.zeros(len(edges) - 1)
    for k in range(len(edges) - 1):
        rows = X[idx == k]
        if len(rows) == 0:
            continue
        lo = rows.assign(**{feature: edges[k]})
        hi = rows.assign(**{feature: edges[k + 1]})
        effects[k] = (predict(model, hi) - predict(model, lo)).mean()
    ale = np.r_[0.0, np.cumsum(effects)]
    centre = np.sum((ale[:-1] + ale[1:]) / 2 * counts) / counts.sum()
    return edges, ale - centre
