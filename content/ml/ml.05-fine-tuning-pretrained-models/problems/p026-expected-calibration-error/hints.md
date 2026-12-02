## Hint 1

For bin `(lo, hi)`, which boolean mask selects its examples? How does it change for the last bin?

## Hint 2

`sel.mean()` is the bin's share `n_bin / n`. Skip bins where `sel.sum() == 0` (no row, nothing added to the ECE).

## Hint 3

```text
edges = linspace(0.5, 1.0, bins + 1)
for k, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
    sel = (conf >= lo) & ((conf < hi) | (k == bins - 1 & conf == hi))   # last bin closed
    if sel.any(): rows.append((lo, hi, n, conf[sel].mean(), correct[sel].mean())); ece += sel.mean() * |gap|
```
