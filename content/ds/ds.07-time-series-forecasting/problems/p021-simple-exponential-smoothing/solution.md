## Approach

Each new observation moves the level a fraction `α` of the way towards it. Unrolling the recursion shows the weights on past values: `α(1 − α)^k` for the value `k` steps back, a geometrically fading memory.

## Code

```python
import numpy as np


def ses_fit(y, alpha, level0):
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha must be between 0 and 1")
    level = float(level0)
    one_step = []
    for v in np.asarray(y, dtype=float):
        one_step.append(level)
        level = alpha * v + (1 - alpha) * level
    return np.array(one_step), level


def ses_forecast(level, h):
    return np.full(h, float(level))
```

## Cost

`O(n)`.

## Another way

`SimpleExpSmoothing(...).fit()` with `optimized=True` also *estimates* `α` (and the initial level) by maximising the fit. A fixed `α` and a known start make the result deterministic, which is what a test needs.
