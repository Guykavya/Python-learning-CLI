## Hint 1

Compute every point's margin `y·f(x)` with labels in −1/+1. Why do we need a small tolerance instead of `== 1` for the points exactly on the
edge of the street?

## Hint 2

```text
yy = where(y > 0, 1, -1); margins = yy * (X @ w + b)
return flatnonzero(margins <= 1 + tol)
margin_width = 2 / norm(w)
```
