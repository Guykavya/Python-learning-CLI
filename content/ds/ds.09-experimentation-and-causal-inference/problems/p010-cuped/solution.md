## Approach

If `x` predicts `y`, part of the variation of `y` is explained before the experiment starts. Removing it leaves the treatment effect unchanged (because `x` is independent of the arm) and removes noise. A correlation of 0.7 halves the variance and so halves the sample you need.

## Code

```python
import math

import numpy as np


def cuped(y, x, treated, max_z=3.5):
    y, x, treated = np.asarray(y, dtype=float), np.asarray(x, dtype=float), np.asarray(treated, dtype=bool)
    smd = (x[treated].mean() - x[~treated].mean()) / math.sqrt((x[treated].var(ddof=1) + x[~treated].var(ddof=1)) / 2)
    z = smd / math.sqrt(1 / treated.sum() + 1 / (~treated).sum())
    if abs(z) > max_z:
        raise ValueError(f"the covariate differs between the arms (z = {z:.1f}): it may not be a pre-treatment measurement")
    theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1)
    return y - theta * (x - x.mean())
```

## Cost

`O(n)`.

## Another way

A regression of `y` on the arm and `x` gives the same adjustment and a standard error with no extra work (`statsmodels` OLS, chapter section 10.4). For a yes/no outcome the gain is small: past spend predicts a single purchase decision only weakly (the chapter's R² was 0.0055 and the standard error fell by 0.3%); for a continuous metric strongly predicted by its own past it is large (power from 0.88 to 0.99).
