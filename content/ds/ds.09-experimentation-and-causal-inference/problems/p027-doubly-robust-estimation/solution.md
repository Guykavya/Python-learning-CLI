## Approach

AIPW is the regression estimate **plus** an IPW-weighted correction of its residuals. If the outcome model is right, the residual terms average to zero and the estimate is the regression estimate; if the outcome model is wrong but the propensity model is right, the weighted residuals remove exactly the bias. Only when **both** are wrong does it fail. That is what "doubly robust" means: two chances to be right.

## Code

```python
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
```

## Cost

Two OLS fits and one logistic regression.

## Another way

The chapter's AIPW estimate 5.027 with a bootstrap interval of [4.80, 5.20]. Doubly robust is **not** a cure for unmeasured confounding: all three estimators (regression, IPW, AIPW) assume that every confounder is in the data (chapter section 11.7: adjusting for what you can measure gave 10.00 against the truth 5.0). In practice cross-fitted machine-learning models for the two nuisance functions ("double machine learning") are the modern version.
