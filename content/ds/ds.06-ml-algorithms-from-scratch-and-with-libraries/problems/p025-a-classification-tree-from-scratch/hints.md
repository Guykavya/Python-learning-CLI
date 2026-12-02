## Hint 1

Split the work in three: `_best_split(rows)` (the vectorised search of p023, over every feature, with the four rules), `_grow(rows, depth)`
(make a node, decide leaf or split, recurse left then right), and a walk from the root for prediction. How will you store the nodes so that
`splits()` can produce the pre-order?

## Hint 2

```text
fit: X32 = float32(X); one-hot Y; nodes = []; grow(all rows, 0)
grow(idx, depth):
    node = {value: Y[idx].mean(0), feature: None, ...}; append; id = len-1
    if pure or depth == max_depth or len(idx) < 2*min_leaf: return id
    f, thr = best_split(idx)            # features in order, keep first best (gain > best + 1e-12)
    if f is None: return id
    left = idx[X32[idx, f] <= thr]; node.left = grow(left, depth+1); node.right = grow(rest, depth+1)
splits(i): [] for a leaf, else [(f, round(thr, 6))] + splits(left) + splits(right)
```
