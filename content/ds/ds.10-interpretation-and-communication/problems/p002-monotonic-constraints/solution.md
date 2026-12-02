## Approach

Domain knowledge goes into the model as a **constraint** instead of hoping the data teaches it. The check `violations` tests the rule directly, row by row, by moving **one feature at a time** and watching the prediction: a model that obeys the rule has zero violations for every grid and every row.

## Code

```python
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier


def constrained_model(X, y, increasing, decreasing):
    if set(increasing) & set(decreasing):
        raise ValueError("a feature cannot be both increasing and decreasing")
    cst = [1 if c in increasing else -1 if c in decreasing else 0 for c in X.columns]
    return HistGradientBoostingClassifier(max_iter=50, random_state=0, monotonic_cst=cst).fit(X, y)


def violations(model, feature, grid, X, direction=1, n=300, seed=0):
    n = min(n, len(X))
    idx = np.random.default_rng(seed).choice(len(X), n, replace=False)
    j = list(X.columns).index(feature)
    bad = 0
    for i in idx:
        rows = np.repeat(X.iloc[[i]].to_numpy(dtype=float), len(grid), axis=0)
        rows[:, j] = grid
        p = model.predict_proba(pd.DataFrame(rows, columns=X.columns))[:, 1]
        bad += bool(np.any(direction * np.diff(p) < -1e-9))
    return bad / n
```

## Cost

`constrained_model`: one boosted fit. `violations`: `n` predictions of `len(grid)` rows.

## Another way

The chapter's numbers on the full data: more delinquencies lowered the predicted risk for 14% of the borrowers in the free model and 0% with constraints; higher income raised it for 37.7% of the borrowers in the free model and 0% with constraints, with the test AUC 0.7914 free versus 0.7927 constrained. Here the free model's income curve is the more embarrassing one: it is noisy because income's effect is smooth and weak. Constraints are also a regularizer: they usually help a little on noisy data.
