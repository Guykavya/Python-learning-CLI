import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose


def strength(component, remainder):
    c, r = np.asarray(component, float), np.asarray(remainder, float)
    total = np.var(c + r)
    if total == 0:
        return 0.0
    return float(max(0.0, 1 - np.var(r) / total))


def seasonal_strength(y, m):
    dec = seasonal_decompose(y, model="additive", period=m)
    seasonal, resid = np.asarray(dec.seasonal, float), np.asarray(dec.resid, float)
    ok = ~np.isnan(resid)
    return strength(seasonal[ok], resid[ok])
