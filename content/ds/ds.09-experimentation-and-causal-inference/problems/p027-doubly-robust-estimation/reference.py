import numpy as np
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression


def aipw_effect(df, treatment, outcome, outcome_cols, propensity_cols, clip=0.01):
    t = df[treatment].to_numpy()
    y = df[outcome].to_numpy(dtype=float)
    Xp = df[list(propensity_cols)].to_numpy(dtype=float)
    e = np.clip(LogisticRegression(C=1e6, max_iter=2000).fit(Xp, t).predict_proba(Xp)[:, 1], clip, 1 - clip)
    Xo = sm.add_constant(df[list(outcome_cols)].astype(float), has_constant="add")
    m1 = sm.OLS(y[t == 1], Xo[t == 1]).fit()
    m0 = sm.OLS(y[t == 0], Xo[t == 0]).fit()
    mu1, mu0 = np.asarray(m1.predict(Xo)), np.asarray(m0.predict(Xo))
    return float(np.mean(mu1 - mu0 + t * (y - mu1) / e - (1 - t) * (y - mu0) / (1 - e)))
