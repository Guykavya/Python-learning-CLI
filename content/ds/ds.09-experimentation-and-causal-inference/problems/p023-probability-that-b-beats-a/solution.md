## Approach

Monte Carlo replaces an integral by an average over samples; the error of `p_better` is about `sqrt(0.25 / draws)` (0.0016 with 100,000 draws). The **expected loss** weighs a wrong decision by how wrong it would be, which makes a rule like "ship if the expected loss is below 0.1 percentage points" more sensible than a bare 95% threshold.

## Code

```python
import numpy as np


def bayes_ab(x_c, n_c, x_t, n_t, a=1.0, b=1.0, draws=100_000, seed=0):
    r = np.random.default_rng(seed)
    p_c = r.beta(a + x_c, b + n_c - x_c, draws)
    p_t = r.beta(a + x_t, b + n_t - x_t, draws)
    diff = p_t - p_c
    return {"p_better": float((diff > 0).mean()), "mean_lift": float(diff.mean()),
            "ci": (float(np.quantile(diff, 0.025)), float(np.quantile(diff, 0.975))),
            "loss_ship": float(np.maximum(-diff, 0).mean()), "loss_hold": float(np.maximum(diff, 0).mean())}
```

## Cost

`O(draws)`.

## Another way

With a flat prior, `P(treatment better)` is close to `1 − (one-sided p-value)` (here 0.919 and 1 − 0.081 = 0.919): the two views often agree numerically while differing in meaning. Next problem: why "stop when P(better) > 95%" does **not** escape the arithmetic of repeated looks.
