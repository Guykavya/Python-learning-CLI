## Approach

The z-statistics at successive looks use overlapping data, so they are strongly correlated and wander like a random walk scaled by `1/sqrt(n)`. Given enough looks the walk crosses ±1.96 almost surely, even with no effect.

## Code

```python
import numpy as np


def peeking_false_positive_rate(K, per_look=200, sims=4000, crit=1.96, seed=0):
    r = np.random.default_rng(seed)
    d = r.normal(size=(sims, K)) * np.sqrt(per_look)
    z = d.cumsum(axis=1) / np.sqrt(per_look * np.arange(1, K + 1))
    return float((np.abs(z) > crit).any(axis=1).mean())
```

## Cost

`O(sims · K)`.

## Another way

The honest alternatives (problem p020 and the next explain problem): a fixed horizon, group-sequential boundaries with a stricter threshold at each look, or an always-valid test. Peeking is allowed for **monitoring** problems (SRM, crashes, guardrails); what is not allowed is **deciding** the primary result at a look.
