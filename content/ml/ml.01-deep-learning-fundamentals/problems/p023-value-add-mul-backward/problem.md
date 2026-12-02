# `Value`: add, mul, backward

Chapter section 7.2. Build the core of a scalar autograd engine. A `Value` holds a number and the gradient of the final output with
respect to it:

```python
class Value:
    def __init__(self, data, _prev=(), _op=""):
        self.data, self.grad = float(data), 0.0
        self._prev, self._op, self._backward = tuple(_prev), _op, (lambda: None)
    def __add__(self, other): ...      # Value + Value, or Value + number
    def __mul__(self, other): ...      # Value * Value, or Value * number
    def backward(self): ...            # fill .grad of every Value the output depends on
```

Rules:

1. `__add__` and `__mul__` accept another `Value` or a plain number (wrap the number in a `Value`). They return a **new** `Value`
   whose `_prev` holds the two inputs and whose `_backward` pushes `out.grad` to them with the local derivative:
   for `+` both get `1 · out.grad`; for `*` each gets `(the other one's data) · out.grad`.
2. Gradients **accumulate** with `+=`: a value used twice (as in `a * a`, or in two branches) receives gradient from every use.
3. `backward()` sets the output's own `grad` to `1.0`, builds a **topological order** of the graph (every node after all the nodes it was
   made from) and calls `_backward` on the nodes in **reverse** of that order, so a node's gradient is complete before it passes it on.
4. Calling `backward()` once on a fresh graph is all the tests do; you do not need to reset gradients.

(`2 + v` and `2 * v` with the number on the left, `-`, `/`, `**` and functions like `tanh` come in p024.)

## Example

```text
a, b, c = Value(2.0), Value(-3.0), Value(10.0)
f = (a * b + c) * (a * b + c)          # (ab + c)^2 = 16
f.backward()
a.grad, b.grad, c.grad  ->  -24.0, 16.0, 8.0
x = Value(3.0); y = x * x + x; y.backward(); x.grad  ->  7.0
```
