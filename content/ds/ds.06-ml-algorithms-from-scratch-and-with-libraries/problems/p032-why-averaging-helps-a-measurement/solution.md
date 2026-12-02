## Approach

The average equals `σ√ρ · c + σ√(1−ρ) · mean(u)`. The two parts are independent, with variances `ρσ²` and `(1−ρ)σ²/n`. The simulation
draws exactly this structure and checks the algebra.

## Code

```python
import numpy as np


def variance_of_average(n_trees, rho, sigma):
    return rho * sigma ** 2 + (1 - rho) * sigma ** 2 / n_trees


def simulate_variance(n_trees, rho, sigma, n_sims, seed):
    r = np.random.default_rng(seed)
    common = r.standard_normal((n_sims, 1))
    own = r.standard_normal((n_sims, n_trees))
    errors = sigma * (np.sqrt(rho) * common + np.sqrt(1 - rho) * own)
    return float(errors.mean(axis=1).var())
```

## Cost

`O(n_sims · n_trees)`.

## Another way

The chapter measured the same effect on real trees: single trees averaged 0.911 test accuracy (from 0.86 to 0.95), the forest of 60 reached
0.942. Bootstrap rows and random features (`max_features`) are the two levers that lower `ρ`; plain bagging with all features gives more
similar trees, so the forest gains less.
