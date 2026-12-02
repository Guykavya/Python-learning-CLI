# Ties: when structures differ

Chapter section 6.5. Six rows, two features, and two equally good splits that send **different** rows left. Hand-trace the program and write
**every line it prints**, in order, in `answer.txt`.

```python
import numpy as np

x0 = np.array([1, 2, 3, 4, 5, 6], dtype=float)
x1 = np.array([1, 4, 5, 2, 6, 3], dtype=float)
y = np.array([0, 0, 1, 0, 1, 1])

def gini(v):
    p = np.bincount(v, minlength=2) / len(v)
    return 1 - np.sum(p ** 2)

def best_for(x):
    v = np.unique(x)
    best = (None, -1.0)
    for t in v[:-1] / 2 + v[1:] / 2:
        L, R = y[x <= t], y[x > t]
        gain = gini(y) - (len(L) * gini(L) + len(R) * gini(R)) / len(y)
        if gain > best[1] + 1e-12:
            best = (t, gain)
    return best

t0, g0 = best_for(x0)
t1, g1 = best_for(x1)
print(f"feature 0: threshold {t0}, gain {g0:.3f}")
print(f"feature 1: threshold {t1}, gain {g1:.3f}")
chosen = 0 if g0 >= g1 - 1e-12 else 1
print("chosen feature:", chosen)
print("rows left, feature 0:", np.flatnonzero(x0 <= t0).tolist())
print("rows left, feature 1:", np.flatnonzero(x1 <= t1).tolist())
```

## Example

For `x = [1, 2]`, `y = [0, 1]` there is one candidate, threshold 1.5, with gain `0.5 − 0 = 0.5`.

## After you answer

`DecisionTreeClassifier(random_state=r)` on these rows may pick feature 1 for some `r`. Why? Is either answer wrong?
