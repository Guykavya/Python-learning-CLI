## Walk-through

**Forward:** `ab = 2 · (−3) = −6`, `s = −6 + 10 = 4`, `e = 4 · 2 = 8` → `e = 8`.

**Order.** `build(e)` → `build(s)` → `build(ab)` → `build(a)` appends **a**, `build(b)` appends **b**, then **ab** is appended;
back in `s`, `build(c)` appends **c**, then **s**; back in `e`, `build(a)` finds `a` already seen; then **e**.
→ `order: a b ab c s e`. Every node comes after the nodes it was made from.

**Backward** (reverse order: e, s, c, ab, b, a), with `e.grad = 1`:

| visit | its grad | what `_backward` does | `a.grad` after |
|---|---|---|---|
| e (`s * a`) | 1 | `s.grad += 2·1 = 2`, `a.grad += 4·1 = 4` | 4 |
| s (`ab + c`) | 2 | `ab.grad += 2`, `c.grad += 2` | 4 |
| c (leaf) | 2 | nothing | 4 |
| ab (`a * b`) | 2 | `a.grad += (−3)·2 = −6`, `b.grad += 2·2 = 4` | −2 |
| b (leaf) | 4 | nothing | −2 |
| a (leaf) | −2 | nothing | −2 |

Last line: `de/da, de/db, de/dc = -2 4 2`.

## Check with calculus

`e = (ab + c)·a = a²b + ac`: `∂e/∂a = 2ab + c = −12 + 10 = −2`, `∂e/∂b = a² = 4`, `∂e/∂c = a = 2`. All three agree.

## The lesson

`a` is used in two places, so its gradient is the **sum** of two contributions: `+4` through the direct use in `e = s · a`, and `−6`
through `ab`. That is why `a.grad` goes from 4 to −2 during the pass, and why `_backward` must use `+=`. Reverse topological order
guarantees that `ab` is visited only after `s` has given it its full gradient (2).
