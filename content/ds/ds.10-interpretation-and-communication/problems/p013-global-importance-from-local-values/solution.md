## Approach

Local values say why **one** prediction is what it is; the mean absolute value over many borrowers says how far this feature typically moves a prediction, in the units of the output (log-odds here). It rewards both large effects and wide spread: a small weight on a wide feature can outweigh a larger weight on a narrow one.

## Code

```python
import numpy as np
import pandas as pd


def shap_importance(PHI, names):
    s = pd.Series(np.abs(np.asarray(PHI, dtype=float)).mean(axis=0), index=list(names), name="mean |phi|")
    return s.sort_values(ascending=False)
```

## Cost

One pass over `PHI`.

## Another way

The chapter's numbers for 120 test borrowers: utilisation 0.63, income 0.33, debt ratio 0.32, delinquencies 0.28, with a rank correlation of 0.85 against permutation importance. They agree on the top and may disagree on the rest, because they answer different questions: how much does the feature **move predictions** versus how much does **accuracy** depend on it.
