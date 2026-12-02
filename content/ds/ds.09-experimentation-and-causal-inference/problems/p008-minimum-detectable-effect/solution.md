## Approach

`n(δ)` is monotone, so the equation `n(δ) = n` has one root, found by halving an interval that contains it. (The fixed-point iteration of the chapter converges too.)

## Code

```python
import math

from scipy import stats


def n_per_arm_prop(p1, delta, alpha=0.05, power=0.8):
    p2 = p1 + delta
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / delta ** 2


def mde_prop(p1, n, alpha=0.05, power=0.8):
    if n <= 0:
        raise ValueError("n must be positive")
    lo, hi = 1e-9, min(1 - p1, 0.5) - 1e-9
    for _ in range(100):
        mid = (lo + hi) / 2
        if n_per_arm_prop(p1, mid, alpha, power) > n:
            lo = mid                                   # still too many users needed: the effect must be bigger
        else:
            hi = mid
    return (lo + hi) / 2
```

## Cost

100 evaluations of the formula.

## Another way

If the MDE is bigger than any lift you could realistically expect, **do not run the test as designed**: it will most probably come back inconclusive. Change the design (a more sensitive metric, variance reduction by CUPED, a bolder change) or accept that you cannot learn this with an experiment.
