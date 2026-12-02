## Hint 1

Convert first, then check: `a = np.asarray(ours, dtype=float)`. What does `a - b` do when `a` has shape `(5, 1)` and `b` has shape `(5,)`?

## Hint 2

```text
a, b = float arrays
if a.shape != b.shape: raise ValueError
if any NaN in a or b: diff = inf
else: diff = max |a - b| as float, or 0.0 when the arrays are empty
ok = diff <= tol
line = f"{name}: max |ours - sklearn| = {diff:.2e} -> MATCH or DIFFERENT"
```
