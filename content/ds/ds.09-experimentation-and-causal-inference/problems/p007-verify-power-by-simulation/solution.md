## Approach

Power is a probability: the share of experiments, in which the effect is really there, that the test detects. Counting rejections over thousands of simulated experiments estimates it; the standard error of the estimate with 20,000 simulations is about 0.003.

## Code

```python
import numpy as np
from scipy import stats


def simulate_power(p1, delta, n, sims=20_000, alpha=0.05, seed=0):
    r = np.random.default_rng(seed)
    x1 = r.binomial(n, p1, sims)
    x2 = r.binomial(n, p1 + delta, sims)
    pooled = (x1 + x2) / (2 * n)
    var = pooled * (1 - pooled) * 2 / n
    ok = var > 0
    z = np.zeros(sims)
    z[ok] = (x2[ok] - x1[ok]) / n / np.sqrt(var[ok])
    return float(np.mean(np.abs(z) > stats.norm.ppf(1 - alpha / 2)))
```

## Cost

`O(sims)`: a few milliseconds.

## Another way

The lessons of the chapter's last two lines: experiments are routinely **under-powered** because the planned effect was wishful (half the lift means power below 30%), and with no effect the test rejects exactly `alpha` of the time: that is what `alpha` means.
