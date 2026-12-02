import numpy as np


def odds_ratio_table(model, X, names):
    X = np.asarray(X, dtype=float)
    sd = X.std(axis=0)
    w = model.coef_[0]
    return {n: float(np.exp(w[j] * sd[j])) for j, n in enumerate(names)}
