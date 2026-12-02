## Hint 1

First find the order. `build(y)`: `y._prev = (m, x)`; `build(m)`: `m._prev = (x, x)`. When is `x` appended, and does it appear twice?
The reverse order is the order of the `after ...` lines.

## Hint 2

`m = x * x` has `self` and `other` both equal to `x`. Its `_backward` calls `give(x, 3 · m.grad)` **twice**. With `=`, what does the
second call do to the first? With `+=`, what do they add up to?

## Hint 3

```text
order: x, m, y        visits: y, m, x
y (+):  give(m, y.grad);  give(x, y.grad)
m (*):  give(x, 3 * m.grad);  give(x, 3 * m.grad)
x:      leaf, nothing
second backward on the same graph: y.grad is reset to 1, but m.grad and x.grad still hold the first run's values
```
