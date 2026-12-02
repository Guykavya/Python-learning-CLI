# Bootstrap samples and out-of-bag rows

Chapter sections 7.1 and 7.2. A random forest trains each tree on a **bootstrap sample**: `n` row indices drawn **with replacement** from
`0 … n−1`. Some rows appear several times, some never; the ones never drawn are the tree's **out-of-bag** (OOB) rows, a free validation set.

Here the draw is written out, so there is no randomness. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import numpy as np

n = 8
boot = np.array([3, 0, 3, 7, 1, 3, 5, 0])
counts = np.bincount(boot, minlength=n)
print("in-bag counts:", counts.tolist())
oob = np.flatnonzero(counts == 0)
print("out-of-bag rows:", oob.tolist())
print("share out of bag:", len(oob) / n)
print("expected share, n = 8:", round((1 - 1 / n) ** n, 3))
print("limit for large n:", round(float(np.exp(-1)), 3))
```

## Example

For `n = 3` and `boot = [2, 2, 0]` the counts are `[1, 0, 2]` and the only out-of-bag row is 1.

## After you answer

Why is a row left out with probability `(1 − 1/n)ⁿ`? Use: each of the `n` draws misses a given row with probability `1 − 1/n`.
