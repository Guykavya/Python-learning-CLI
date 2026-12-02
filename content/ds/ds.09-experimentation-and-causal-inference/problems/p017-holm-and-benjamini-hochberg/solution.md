## Approach

Holm tightens the threshold for the smallest p-values and relaxes it as it goes down the list, stopping at the first failure; it is uniformly more powerful than Bonferroni and valid under any dependence. BH allows a rank-dependent threshold `k/m · q` and rejects everything up to the last rank that passes: it controls the **share** of false discoveries instead of the chance of any.

## Code

```python
import numpy as np


def holm(p, alpha=0.05):
    p = np.asarray(p, dtype=float)
    m = len(p)
    reject = np.zeros(m, dtype=bool)
    for rank, idx in enumerate(np.argsort(p, kind="stable")):
        if p[idx] <= alpha / (m - rank):
            reject[idx] = True
        else:
            break
    return reject


def benjamini_hochberg(p, q=0.05):
    p = np.asarray(p, dtype=float)
    m = len(p)
    order = np.argsort(p, kind="stable")
    below = np.flatnonzero(p[order] <= np.arange(1, m + 1) / m * q)
    reject = np.zeros(m, dtype=bool)
    if len(below):
        reject[order[: below.max() + 1]] = True
    return reject
```

## Cost

`O(m log m)`.

## Another way

The chapter's simulation of 100 tests of which 20 are real: uncorrected finds 85% of the real effects but makes a false claim in 98% of experiments; Holm finds 32% with a 4% chance of any false claim; BH finds 61% with 40% chance of any false claim and 3.9% of its claims false. **Choose the error you can afford**: FWER when one false claim is costly (a launch), FDR when you screen many candidates and will follow up.
