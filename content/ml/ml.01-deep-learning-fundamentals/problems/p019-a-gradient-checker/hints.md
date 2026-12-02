## Hint 1

How do you visit every entry of an array whose shape you do not know in advance (2-D, 1-D, 3-D)? Which NumPy helper yields index
tuples like `(0, 1, 1)`?

## Hint 2

Inside the loop you change `p[idx]`, call `f()`, change it again, call `f()` again. `f` sees the change because it reads the same array
object. Before you touch the entry, save `old = p[idx]`; at the end, `p[idx] = old`. Which relative error formula keeps `0/0` away?

## Hint 3

```text
_, grads = f()
worst = 0
for p, g in zip(params, grads):
    for idx in np.ndindex(p.shape):
        old = p[idx]
        p[idx] = old + eps;  Lp = f()[0]
        p[idx] = old - eps;  Lm = f()[0]
        p[idx] = old
        n = (Lp - Lm) / (2*eps)
        worst = max(worst, |g[idx] - n| / max(|g[idx]| + |n|, 1e-12))
return float(worst)
```
