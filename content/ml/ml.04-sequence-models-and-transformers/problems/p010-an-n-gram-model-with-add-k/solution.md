## Approach

Two counters over the training text, one for (context, next) and one for the context, then the smoothed ratio for every position of the
validation text. Additive smoothing pretends every one of the `V` possible next tokens was seen `k` extra times, so nothing has
probability 0 and an unseen context gets the uniform distribution.

## Code

```python

import math
from collections import Counter


def ngram_val_loss(train, val, n, k, V):
    """Average cross-entropy (natural log) on val of an add-k smoothed n-gram model counted on train."""
    train, val = [int(t) for t in train], [int(t) for t in val]
    c = n - 1                                                       # context length
    joint, ctx = Counter(), Counter()
    for i in range(c, len(train)):
        context = tuple(train[i - c:i])
        joint[context + (train[i],)] += 1
        ctx[context] += 1
    total = 0.0
    for i in range(c, len(val)):
        context = tuple(val[i - c:i])
        p = (joint[context + (val[i],)] + k) / (ctx[context] + k * V)
        total -= math.log(p)
    return total / (len(val) - c)
```

## Complexity

O(len(train) · n) to count and O(len(val) · n) to score (building the tuple keys costs `n`). The chapter's version packs each context
into one integer (`ctx * V + token`) and uses `np.unique` and `np.searchsorted`, which is the same counting, vectorised, for 500,000
characters.

## Another way

Better smoothing exists: **backoff** and **interpolation** (Kneser-Ney) fall back to the `(n-1)`-gram when a context is rare instead of
to the uniform guess. That fixes the rise of the loss for long contexts that the chapter measured (best at the 4-gram, worse at 5 and 6),
and was the state of the art before neural language models.
