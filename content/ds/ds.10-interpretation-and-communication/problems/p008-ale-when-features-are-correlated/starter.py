import numpy as np
import pandas as pd


def ale_1d(model, X, feature, n_bins=10, predict=lambda m, d: m.predict_proba(d)[:, 1]):
    edges = np.unique(np.quantile(X[feature].to_numpy(), np.linspace(0, 1, n_bins + 1)))
    return edges, np.zeros(len(edges))
