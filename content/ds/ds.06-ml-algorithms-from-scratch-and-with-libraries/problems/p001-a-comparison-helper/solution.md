## Approach

The helper must never say MATCH by accident. Three accidents are possible: broadcasting (a `(5, 1)` minus a `(5,)` gives a `(5, 5)` table,
whose maximum means nothing), an empty array (`np.max` raises), and NaN (`np.max` returns `nan`, which compares False with everything).

## Code

```python
import numpy as np


def compare(name, ours, theirs, tol=1e-6):
    a = np.asarray(ours, dtype=float)
    b = np.asarray(theirs, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"{name}: shapes differ, {a.shape} against {b.shape}")
    if np.isnan(a).any() or np.isnan(b).any():
        diff = float("inf")
    else:
        diff = float(np.max(np.abs(a - b))) if a.size else 0.0
    ok = diff <= tol
    verdict = "MATCH" if ok else "DIFFERENT"
    return ok, diff, f"{name}: max |ours - sklearn| = {diff:.2e} -> {verdict}"
```

## Cost

One pass over the arrays.

## Another way

`np.testing.assert_allclose(ours, theirs, rtol=0, atol=tol)` raises with a detailed report; it also refuses mismatched shapes when you pass
`strict=True`. A relative tolerance (`rtol`) is better when the numbers are large (a weight of 10,000 matching to 1e-6 absolute is asking for
12 significant digits).
