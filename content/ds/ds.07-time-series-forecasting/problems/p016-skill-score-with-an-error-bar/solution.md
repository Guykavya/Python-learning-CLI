## Approach

The error of a model at an origin is one number; the skill over several origins is a ratio of two means. Resampling origins with replacement shows how much that ratio would
move if the world had given us a different set of origins. Using the same resample for both models keeps the comparison **paired**: an origin that is hard for one is hard for
the other.

## Code

```python
import numpy as np


def _origin_errors(bt):
    return (bt["actual"] - bt["forecast"]).abs().groupby(bt["origin"]).mean()


def skill_ci(bt_model, bt_base, n_boot=4000, seed=0):
    em, eb = _origin_errors(bt_model), _origin_errors(bt_base)
    if len(em) != len(eb) or not (em.index == eb.index).all():
        raise ValueError("compare models on identical origins")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(em), (n_boot, len(em)))
    boots = 1 - em.to_numpy()[idx].mean(axis=1) / eb.to_numpy()[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return float(1 - em.mean() / eb.mean()), float(lo), float(hi)
```

## Cost

`O(n_boot · n_origins)` (a matrix of indices).

## Another way

The chapter's verdict uses this interval: *beats* if `lo > 0`, *loses to* if `hi < 0`, otherwise *not distinguishable from*. Overlapping test windows (`step < h`) make the origins
correlated, so the interval is too narrow: keep `step >= h` when you want to trust it.
