## Approach

Each arm contributes its own variance of the mean, `s²/n`. The Welch-Satterthwaite formula weights the two degrees of freedom by how much each variance contributes, so a very noisy small arm lowers the effective degrees of freedom.

## Code

```python
import math

import numpy as np
from scipy import stats


def welch(y_c, y_t, alpha=0.05):
    y_c, y_t = np.asarray(y_c, dtype=float), np.asarray(y_t, dtype=float)
    if len(y_c) < 2 or len(y_t) < 2:
        raise ValueError("each arm needs at least 2 values")
    n_c, n_t = len(y_c), len(y_t)
    v_c, v_t = y_c.var(ddof=1) / n_c, y_t.var(ddof=1) / n_t
    diff = float(y_t.mean() - y_c.mean())
    se = math.sqrt(v_c + v_t)
    df = (v_c + v_t) ** 2 / (v_c ** 2 / (n_c - 1) + v_t ** 2 / (n_t - 1))
    t = diff / se
    half = stats.t.ppf(1 - alpha / 2, df) * se
    return {"diff": diff, "se": se, "t": t, "df": float(df), "p_value": float(2 * stats.t.sf(abs(t), df)),
            "ci_low": diff - half, "ci_high": diff + half}
```

## Cost

`O(n)`.

## Another way

With thousands of users the `t` and normal distributions are practically the same; the distinction matters for small tests. Revenue per user is heavy-tailed: the mean is dominated by a few whales (problem p013).
