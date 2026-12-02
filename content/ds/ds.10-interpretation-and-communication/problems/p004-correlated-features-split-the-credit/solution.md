## Approach

Permutation importance asks "what if this information were useless?" When two columns hold the same information, removing one leaves the other, so the single-column drop understates the pair. Shuffling the group's rows **together** keeps each row's values consistent among themselves but pairs them with the wrong borrower, which removes the group's information as a whole.

## Code

```python
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


def grouped_permutation_importance(model, X, y, groups, n_repeats=10, seed=0):
    rng = np.random.default_rng(seed)
    base = roc_auc_score(y, model.predict_proba(X)[:, 1])
    out = {}
    for name, cols in groups.items():
        drops = []
        for _ in range(n_repeats):
            Xp = X.copy()
            perm = rng.permutation(len(X))
            Xp[cols] = X[cols].to_numpy()[perm]
            drops.append(base - roc_auc_score(y, model.predict_proba(Xp)[:, 1]))
        out[name] = (float(np.mean(drops)), float(np.std(drops)))
    return pd.DataFrame(out, index=["mean AUC drop", "std"]).T
```

## Cost

`len(groups) × n_repeats` predictions on the validation set.

## Another way

The chapter's numbers: `income` alone 0.0152, `income_k` alone 0.0163, both as a group 0.0507. The statement "income_k is unimportant" would be false: income matters, whichever column carries it. You can also drop the duplicate before computing importance, or pick the groups by clustering the features on their correlation.
