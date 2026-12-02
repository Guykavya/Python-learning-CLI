import numpy as np
from sklearn.linear_model import LogisticRegression


def wsmd(x, t, w):
    x, t, w = np.asarray(x, dtype=float), np.asarray(t), np.asarray(w, dtype=float)
    m1 = np.average(x[t == 1], weights=w[t == 1])
    m0 = np.average(x[t == 0], weights=w[t == 0])
    v = (x[t == 1].var(ddof=1) + x[t == 0].var(ddof=1)) / 2
    return float((m1 - m0) / np.sqrt(v))


def ipw_effect(df, treatment, outcome, confounders, clip=0.01):
    t = df[treatment].to_numpy()
    y = df[outcome].to_numpy(dtype=float)
    X = df[list(confounders)].to_numpy(dtype=float)
    e = LogisticRegression(C=1e6, max_iter=2000).fit(X, t).predict_proba(X)[:, 1]
    e = np.clip(e, clip, 1 - clip)
    w = np.where(t == 1, 1 / e, 1 / (1 - e))
    effect = np.average(y[t == 1], weights=w[t == 1]) - np.average(y[t == 0], weights=w[t == 0])
    ones = np.ones(len(df))
    return {"effect": float(effect), "ess": float(w.sum() ** 2 / (w ** 2).sum()), "max_weight": float(w.max()),
            "smd_before": {c: wsmd(df[c], t, ones) for c in confounders}, "smd_after": {c: wsmd(df[c], t, w) for c in confounders}}
