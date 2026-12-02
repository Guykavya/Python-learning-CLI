## Approach

The standard error of a ratio of per-user sums depends on how clicks and views **co-vary across users**: heavy users have many of both. The delta method (a first-order Taylor expansion) turns that into a formula; the bootstrap over users is the check.

## Code

```python
import numpy as np


def ratio_metric_se(clicks, views):
    c, v = np.asarray(clicks, dtype=float), np.asarray(views, dtype=float)
    n = len(c)
    R = c.sum() / v.sum()
    var = (np.var(c, ddof=1) - 2 * R * np.cov(c, v)[0, 1] + R ** 2 * np.var(v, ddof=1)) / n
    return float(R), float(np.sqrt(var) / v.mean())
```

## Cost

`O(n)`.

## Another way

The chapter's numbers: CTR 0.0494; impression-level standard error 0.00061 (wrong), delta method 0.00091, bootstrap over users 0.00090: the naive error is 1.5 times too small, so its z-statistics are inflated by the same factor. **Analyse at the level you randomised.**
