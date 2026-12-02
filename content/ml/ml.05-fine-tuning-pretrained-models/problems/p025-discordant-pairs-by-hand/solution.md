## Approach

Boolean masks select the two discordant cells; the difference of accuracies is their difference divided by `n`, because the
concordant examples count equally for both models.

## Code

```python
import numpy as np


def discordant(correct_a, correct_b):
    ca, cb = np.asarray(correct_a, dtype=bool), np.asarray(correct_b, dtype=bool)
    if ca.shape != cb.shape or ca.size == 0:
        raise ValueError("correct_a and correct_b must have the same, non-zero length")
    b, c = int((ca & ~cb).sum()), int((~ca & cb).sum())
    return b, c, (b - c) / ca.size
```

## Complexity

`O(n)`.

## Another way

With SciPy: `binomtest(b, b + c, 0.5).pvalue` is the exact McNemar p-value. In the chapter, DistilBERT vs TF-IDF had `b = 145`,
`c = 111` (p = 0.039): the 810 examples on which they agreed did not enter the test at all.
