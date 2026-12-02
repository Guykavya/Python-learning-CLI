## Approach

Set the feature to a value for everybody, predict, and look at either each row's answer (ICE) or the mean (partial dependence). The mean shows the **shape** of the average dependence; the individual curves show whether that shape is true for everybody or an average of different stories.

## Code

```python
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
```

## Cost

`len(grid)` predictions on `len(X)` rows.

## Another way

The chapter's numbers: the average predicted default probability stays at 0.069 for utilisation up to 0.27, then climbs to 0.497 at 0.80. The weak point of partial dependence: it sets the feature to values that may be **impossible for that borrower** (a very high loan for a low income), where the model only extrapolates. ALE (problem p008) averages local changes instead.
