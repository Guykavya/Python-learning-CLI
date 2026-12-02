## Approach

Revealing feature `j` changes a linear score by exactly `w_j (x_j − background value)` regardless of which other features are already revealed; averaged over the background rows that is `w_j (x_j − mean_j)`. Every ordering gives the same number, so the Shapley average is that number.

## Code

```python
import numpy as np


def linear_shap(w, x, background_mean):
    return np.asarray(w, dtype=float) * (np.asarray(x, dtype=float) - np.asarray(background_mean, dtype=float))
```

## Cost

`O(d)`.

## Another way

The chapter checked this against the enumeration of p010: the largest difference was 1.7e-16, so the enumeration code is right. Use this closed form as a **unit test of any Shapley code**. Note the scale: it is exact for the log-odds (or any linear score); on the probability scale the logistic function bends the contributions and the closed form no longer applies.
