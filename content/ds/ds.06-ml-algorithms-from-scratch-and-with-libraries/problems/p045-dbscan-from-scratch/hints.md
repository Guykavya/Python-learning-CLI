## Hint 1

Precompute every point's neighbour list once (from the squared-distance table, `<= eps²`). A cluster grows like a flood fill: which points
are allowed to spread the flood further, and which only get labelled?

## Hint 2

```text
neigh[i] = flatnonzero(d2[i] <= eps**2); core = len(neigh) >= min_samples
labels = -1 everywhere; label = 0
for i in order: if labelled or not core: continue
    stack = [i]
    while stack: p = stack.pop()
        if labels[p] == -1: labels[p] = label; if core[p]: stack.extend(unlabelled neighbours of p)
    label += 1
```
