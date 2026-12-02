import numpy as np
import pandas as pd


def ice(model, X, feature, grid):
    out = np.empty((len(X), len(grid)))
    for k, v in enumerate(grid):
        Xv = X.copy()
        Xv[feature] = v
        out[:, k] = model.predict_proba(Xv)[:, 1]
    return out


def partial_dependence_manual(model, X, feature, grid):
    return ice(model, X, feature, grid).mean(axis=0)
