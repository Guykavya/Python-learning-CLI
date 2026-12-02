## Approach

An experiment "crosses" if `Z_k > c sqrt(K/k)` for some `k`, i.e. if `Z_k sqrt(k/K) > c`. So the largest value of `Z_k sqrt(k/K)` over the looks is a single statistic whose `1 − α` quantile is exactly the `c` that gives overall error `α`.

## Code

```python
import numpy as np


def obf_boundaries(K, alpha=0.05, sims=20_000, seed=0):
    r = np.random.default_rng(seed)
    k = np.arange(1, K + 1)
    S = r.normal(size=(sims, K)).cumsum(axis=1)
    Z = np.abs(S) / np.sqrt(k)
    c = np.quantile((Z * np.sqrt(k / K)).max(axis=1), 1 - alpha)
    return c * np.sqrt(K / k)
```

## Cost

`O(sims · K)`.

## Another way

Pocock uses one constant `c` for every look (found as the `1 − α` quantile of `max_k Z_k`: 2.414 for 5 looks); it stops earlier on average but loses power. The chapter's comparison with 5 looks: O'Brien-Fleming power 0.791 against 0.803 for the fixed horizon, using 80% of the planned sample on average when the effect is real; Pocock 0.712 with 71%. (The tolerances here are looser than the chapter's because 20,000 simulations replace 400,000.)
