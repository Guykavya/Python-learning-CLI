# Trace the first split

Chapter sections 6.2 and 6.3. Eight points, two features. Hand-trace the program and write **every line it prints**, in order, in
`answer.txt`. Fractions are your friend: Gini of `a` zeros and `b` ones is `1 − (a² + b²)/(a + b)²`.

```python
import numpy as np

X = np.array([[1, 7], [2, 3], [3, 8], [4, 2], [5, 6], [6, 1], [7, 5], [8, 4]], dtype=float)
y = np.array([0, 0, 1, 0, 0, 1, 1, 1])

def gini(v):
    p = np.bincount(v, minlength=2) / len(v)
    return 1 - np.sum(p ** 2)

candidates = [(0, 2.5), (0, 3.5), (0, 4.5), (0, 5.5), (1, 3.5), (1, 4.5), (1, 5.5)]
best = None
for f, t in candidates:
    left, right = y[X[:, f] <= t], y[X[:, f] > t]
    w = (len(left) * gini(left) + len(right) * gini(right)) / len(y)
    print(f"feature {f} <= {t}: left {len(left)}, right {len(right)}, weighted gini {w:.3f}")
    if best is None or w < best[2] - 1e-12:
        best = (f, t, w)
print(f"chosen: feature {best[0]} <= {best[1]}, gain {gini(y) - best[2]:.3f}")
```

## Example

A split sending `[0, 0]` left and `[1, 1, 0, 1, 1, 0]` right has weighted Gini `(2·0 + 6·(1 − (4 + 16)/36)) / 8 = 0.333`.

## After you answer

Which rows would the next split try to separate on the left side of the chosen split?
