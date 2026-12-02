import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier


def constrained_model(X, y, increasing, decreasing):
    if set(increasing) & set(decreasing):
        raise ValueError("a feature cannot be both increasing and decreasing")
    cst = [1 if c in increasing else -1 if c in decreasing else 0 for c in X.columns]
    return HistGradientBoostingClassifier(max_iter=50, random_state=0, monotonic_cst=cst).fit(X, y)


def violations(model, feature, grid, X, direction=1, n=300, seed=0):
    n = min(n, len(X))
    idx = np.random.default_rng(seed).choice(len(X), n, replace=False)
    j = list(X.columns).index(feature)
    bad = 0
    for i in idx:
        rows = np.repeat(X.iloc[[i]].to_numpy(dtype=float), len(grid), axis=0)
        rows[:, j] = grid
        p = model.predict_proba(pd.DataFrame(rows, columns=X.columns))[:, 1]
        bad += bool(np.any(direction * np.diff(p) < -1e-9))
    return bad / n
