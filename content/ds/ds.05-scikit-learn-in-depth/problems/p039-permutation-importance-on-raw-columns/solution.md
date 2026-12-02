## Approach

Shuffling a raw column before the pipeline means all the one-hot columns made from it are shuffled together, so the importance belongs to the raw column. That is the advantage over importances of processed columns, which a one-hot encoding spreads over many names.

## Code

```python
import pandas as pd
from sklearn.inspection import permutation_importance


def raw_importance(pipe, X_test, y_test, seed):
    r = permutation_importance(pipe, X_test, y_test, n_repeats=5, random_state=seed, scoring="neg_mean_absolute_error")
    return pd.Series(r.importances_mean, index=X_test.columns).sort_values(ascending=False)
```

## Cost

`n_repeats` x `n_columns` predictions of the whole test table.

## Another way

Look at `r.importances_std` too: an importance smaller than its spread is not real. Use a **held-out** table, not the training rows, or the importance of a flexible model will show what it memorised.
