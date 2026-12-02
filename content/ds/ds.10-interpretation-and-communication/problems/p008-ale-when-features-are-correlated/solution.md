## Approach

ALE answers "how does the prediction change when this feature moves a little, **among rows where that value is realistic**?" and adds those local changes up. Because every difference is taken at a row's own other values, the model is never asked about a combination of features that does not occur. The centring makes the curve show **relative** effects, so curves of different features are comparable.

## Code

```python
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
```

## Cost

Two predictions per row, plus the quantiles.

## Another way

The synthetic model here depends only on `x1 − x2`, which is within 0.1 of zero for every real row; partial dependence puts `x1` at 2 while `x2` stays around 0 and reports a huge effect that no real row has. In the chapter, `loan_amount` (correlation 0.72 with income) gave ALE and PDP curves that were close, because the boosted model uses the loan amount weakly. The honest summary: PDP and ALE agree when the features are nearly independent or the model is nearly additive; when they disagree, trust ALE (and say that the PDP is extrapolating).
