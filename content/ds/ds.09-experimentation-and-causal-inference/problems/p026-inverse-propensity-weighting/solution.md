## Approach

Treated units with a *low* chance of treatment are rare and informative about what would have happened to similar untreated units, so they get a **large** weight; the weighted groups look alike on the covariates. The check that matters is the **balance after weighting** (SMDs below 0.1): the weighting is only worth as much as the balance it achieves.

## Code

```python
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
```

## Cost

One logistic regression and a few passes over the data.

## Another way

The chapter's numbers: IPW 5.059 (truth 5.0), largest weight 44, effective sample size 22,728 of 40,000; SMDs from 1.002 and 0.449 down to 0.007 and −0.007. **Capping** the weights at their 99th percentile moved the estimate to 6.118: it reduces the variance but adds bias, so trimming is a trade, not a free fix. Matching and stratification on the propensity score are the other two uses of the same score.
