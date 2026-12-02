# Trace DBSCAN

Chapter section 10.4. Nine points on a line, `eps = 1.1`, `min_samples = 3` (a point counts itself). Hand-trace the program and write **every
line it prints**, in order, in `answer.txt`.

```python
import numpy as np
from sklearn.cluster import DBSCAN

x = np.array([0, 1, 2, 3, 6, 7, 10, 11, 12], dtype=float)
eps, min_samples = 1.1, 3
counts = [int(np.sum(np.abs(x - v) <= eps)) for v in x]
core = [c >= min_samples for c in counts]
for i, v in enumerate(x):
    near_core = any(core[j] and abs(x[j] - v) <= eps for j in range(len(x)))
    kind = "core" if core[i] else ("border" if near_core else "noise")
    print(f"{v:g}: {counts[i]} in reach, {kind}")
labels = DBSCAN(eps=eps, min_samples=min_samples).fit(x[:, None]).labels_
print("labels:", labels.tolist())
```

`DBSCAN` numbers the clusters 0, 1, … in the order it meets their first core point (by index) and gives noise the label `−1`.

## Example

A point at 5 alone would print `5: 1 in reach, noise`.

## After you answer

Points 6 and 7 are close to each other. Why are they still noise, and which single change of a parameter would make them a cluster?
