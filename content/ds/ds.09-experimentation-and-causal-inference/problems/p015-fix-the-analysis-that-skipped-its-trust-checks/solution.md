## What was wrong

1. Duplicated events counted a user twice: the sample sizes and the variance are wrong (and a user's conversion may be double-counted).
2. With an SRM the two arms no longer contain comparable users; whatever the lift says is produced by the bug.

## Code

```python
import math

import numpy as np
from scipy import stats


def analyse(df, planned_share=0.5):
    d = df.drop_duplicates("user", keep="first")
    removed = int(len(df) - len(d))
    n_c, n_t = int((d["arm"] == 0).sum()), int((d["arm"] == 1).sum())
    total = n_c + n_t
    srm_p = float(stats.chisquare([n_c, n_t], [total * (1 - planned_share), total * planned_share])[1])
    if srm_p < 0.001:
        return {"status": "refused", "reason": f"sample ratio mismatch (p = {srm_p:.2e}): the arms are not comparable, fix the experiment before reading any metric",
                "srm_p": srm_p, "duplicates_removed": removed}
    x_c, x_t = int(d.loc[d["arm"] == 0, "converted"].sum()), int(d.loc[d["arm"] == 1, "converted"].sum())
    p_c, p_t = x_c / n_c, x_t / n_t
    pooled = (x_c + x_t) / total
    z = (p_t - p_c) / math.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    se = math.sqrt(p_c * (1 - p_c) / n_c + p_t * (1 - p_t) / n_t)
    return {"status": "ok", "n_control": n_c, "n_treatment": n_t, "lift": p_t - p_c, "ci_low": p_t - p_c - 1.96 * se, "ci_high": p_t - p_c + 1.96 * se,
            "p_value": float(2 * stats.norm.sf(abs(z))), "srm_p": srm_p, "duplicates_removed": removed}
```

## Cost

`O(n)`.

## Another way

The chapter's checklist before reading any result: planned versus observed sample ratio (p < 0.001 means stop); whether users in each arm experienced what was intended; balance on pre-experiment covariates; the A/A history of the platform; data quality (duplicates, bots, test accounts); duration in whole weeks. In the chapter's project the same three bugs (a crash for 18% of treated Android users, a bot filter in the treatment arm only, 2% duplicated events) were found by exactly this audit.
