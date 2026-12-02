## Hint 1

For `out = self * other`, if you nudge `self.data` by a tiny amount, how much does `out.data` change? That is the local derivative.
The chain rule then says: `self.grad` gets that local derivative **times** `out.grad`. Why must it be `+=` and not `=`?

## Hint 2

`_backward` is a small function defined **inside** `__mul__`: it can use `self`, `other` and `out` from there (a closure, core track).
For `backward()`, think of the order: can a node pass its gradient on before every node that used it has finished? A depth-first walk
that appends a node **after** all its `_prev` gives an order where every node comes after its inputs; reverse it.

## Hint 3

```text
build(v):  if v not seen: mark seen; for p in v._prev: build(p); order.append(v)
backward():
    order = []; build(self)
    self.grad = 1.0
    for v in reversed(order): v._backward()
```
