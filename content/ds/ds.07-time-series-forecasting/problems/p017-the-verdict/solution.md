## Approach

The decision rule turns an interval into a sentence the business can act on. "No better" is a legitimate and common outcome: it means the data cannot separate the model from the baseline, so
the simpler forecaster should be kept.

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


def verdict(name, bt_model, bt_base):
    try:
        point, lo, hi = skill_ci(bt_model, bt_base)
    except ValueError as err:
        raise ValueError(f"{name}: {err}") from None
    if lo > 0:
        return "beats"
    if hi < 0:
        return "worse"
    return "no better"
```

## Cost

One bootstrap.

## Another way

Make the decision rule explicit in the report (and the seed and number of resamples) so that two people running the same backtest get the same verdict. A stricter policy can demand a minimum gain
(for example `lo > 0.05`) when switching models has a cost.
