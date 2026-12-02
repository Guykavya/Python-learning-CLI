## Approach

With 92% zeros and a long right tail, a handful of orders of 500 against a typical 22 decide the plain comparison. Capping removes that influence at the price of estimating a slightly different quantity.

## Code

```python
import math

import numpy as np
from scipy import stats

def welch(y_c, y_t, alpha=0.05):
    y_c, y_t = np.asarray(y_c, dtype=float), np.asarray(y_t, dtype=float)
    n_c, n_t = len(y_c), len(y_t)
    v_c, v_t = y_c.var(ddof=1) / n_c, y_t.var(ddof=1) / n_t
    diff = float(y_t.mean() - y_c.mean())
    se = math.sqrt(v_c + v_t)
    df = (v_c + v_t) ** 2 / (v_c ** 2 / (n_c - 1) + v_t ** 2 / (n_t - 1))
    half = stats.t.ppf(1 - alpha / 2, df) * se
    return {"diff": diff, "se": se, "t": diff / se, "df": float(df), "p_value": float(2 * stats.t.sf(abs(diff / se), df)), "ci_low": diff - half, "ci_high": diff + half}


def winsorised_welch(y_c, y_t, q=0.995, alpha=0.05):
    y_c, y_t = np.asarray(y_c, dtype=float), np.asarray(y_t, dtype=float)
    cap = float(np.quantile(np.r_[y_c, y_t], q))
    out = welch(np.minimum(y_c, cap), np.minimum(y_t, cap), alpha)
    out["cap"] = cap
    return out
```

## Cost

One sort (`np.quantile`) and a Welch test.

## Another way

Other options for heavy tails (chapter section 5.3): analyse **conversion** and **average order value** separately, bootstrap the interval, or use a log transform of positive values. **Never remove outliers after seeing which arm they fall in.** And remember the lesson of the numbers: with 60,000 users and a real 5% revenue lift neither version finds it; the experiment is under-powered for revenue.
