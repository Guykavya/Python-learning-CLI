# What `C` does

Chapter section 3.4. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import numpy as np
from sklearn.linear_model import LogisticRegression

X = np.array([[-2.0, 1.0], [-1.0, -1.0], [1.0, 1.0], [2.0, -1.0]])
y = np.array([0, 0, 1, 1])
norms = {}
for C in [100, 0.01, 1e6, 1]:
    m = LogisticRegression(C=C, tol=1e-10, max_iter=100000).fit(X, y)
    norms[C] = float(np.linalg.norm(m.coef_))
print("smallest to largest |w|:", sorted(norms, key=norms.get))
print("C=0.01 below 0.1:", norms[0.01] < 0.1)
print("larger C, larger |w|:", norms[0.01] < norms[1] < norms[100] < norms[1e6])
print("C=1e6 more than twice C=100:", norms[1e6] > 2 * norms[100])
print("separable:", bool(np.all((X[:, 0] > 0) == (y == 1))))
```

Things you can work out without running anything:

- The objective is `½‖w‖² + C · Σ logloss`. Bigger `C` = weaker penalty.
- With a very small `C` the weights stay near 0, where every `p ≈ 0.5`, so `w ≈ −C · Σ x_i (0.5 − y_i)` (one gradient step from 0, the
  penalty's pull balancing the loss's push). Compute that for the first feature.
- The two classes are separated by the sign of the first feature. Without a penalty, the log loss keeps falling as `|w|` grows, so there
  is no finite best `w`. With a penalty there is one, and it keeps growing as `C` grows (roughly like `log C` here).

## Example

A list sorted by value prints like `[0.5, 2, 30.0]`. Python prints `1e6` as `1000000.0`.

## After you answer

What would happen to `|w|` with no penalty at all on these four points?
