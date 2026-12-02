## Approach

The Wilson interval shifts its centre towards 0.5 and widens for small `n`: it asks "which true rates would make this observation unsurprising?". It never leaves [0, 1] and is wide where the data are few, which is exactly the honest message for a 44-question test set.

## Code

```python
import math


def wilson_interval(successes, n, z=1.96):
    if n <= 0:
        raise ValueError("n must be positive")
    if not 0 <= successes <= n:
        raise ValueError("successes must be between 0 and n")
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))
```

## Cost

`O(1)`.

## Another way

`mean ± 1.96 · sqrt(p(1−p)/n)` (the Wald interval) gives a zero-width interval at 0/10 and 10/10. Use Wilson (or Clopper-Pearson) for evaluation sets. The chapter's headline: a score of 0.61 on 44 questions is anywhere between 0.47 and 0.74.
