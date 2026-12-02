## Approach

Every prefix of a substring of `train` is itself a substring of `train`, so the lengths that match form an unbroken run `1 … n`: growing
`n` one character at a time until the test fails finds the longest one. The cap keeps the cost bounded and the threshold of 5 ignores
matches that any English text would have ("the ", "tion").

## Code

```python

import numpy as np


def mean_longest_match(s, train, step=10, cap=80):
    """For start positions 0, step, 2*step, ... (while i < len(s) - cap): the length of the longest prefix of s[i:]
    (at most cap) that occurs verbatim in train, counted as 0 when it is shorter than 5. Returns the mean, or 0.0 if no start."""
    best = []
    for i in range(0, len(s) - cap, step):
        n = 5
        while n < cap and s[i:i + n + 1] in train:
            n += 1
        best.append(n if s[i:i + n] in train else 0)
    return float(np.mean(best)) if best else 0.0
```

## Complexity

Each `in` test scans `train`: O(len(train) · n). With `k = len(s) / step` starts and up to `cap` tests each, about
O(k · cap · len(train)), fine for a few hundred starts on half a megabyte. A **suffix array** or **suffix automaton** of `train` answers
"longest match starting here" in time proportional to the match length, which is what large-scale memorisation studies use.

## Another way

Binary search on `n` (valid because the matching lengths are a prefix-closed run) needs `log cap` substring tests per start instead of
up to `cap`. Studies of large models measure "extractable memorisation" this way: prompt with a training prefix and check whether the
next 50 tokens are reproduced verbatim.
