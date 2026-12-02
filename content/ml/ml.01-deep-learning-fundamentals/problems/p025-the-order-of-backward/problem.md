# The order of backward

Chapter section 7.2. This is the chapter's `Value` cut down to `+` and `*`, with a `label` on every node so you can follow it. One
change: `_prev` is a **tuple**, so the inputs are visited in the order they were given (the chapter's `set` has no fixed order).

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
class Value:
    def __init__(self, data, label, _prev=()):
        self.data, self.grad, self.label = data, 0, label
        self._prev, self._backward = _prev, (lambda: None)

    def __add__(self, other):
        out = Value(self.data + other.data, "?", (self, other))
        def _backward():
            self.grad += out.grad
            other.grad += out.grad
        out._backward = _backward
        return out

    def __mul__(self, other):
        out = Value(self.data * other.data, "?", (self, other))
        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _backward
        return out

    def backward(self, a):
        order, seen = [], set()
        def build(v):
            if v not in seen:
                seen.add(v)
                for p in v._prev:
                    build(p)
                order.append(v)
        build(self)
        print("order:", " ".join(v.label for v in order))
        self.grad = 1
        for v in reversed(order):
            v._backward()
            print(f"visit {v.label}: its grad {v.grad} | a.grad so far {a.grad}")

a, b, c = Value(2, "a"), Value(-3, "b"), Value(10, "c")
ab = a * b; ab.label = "ab"
s = ab + c; s.label = "s"
e = s * a; e.label = "e"
print("e =", e.data)
e.backward(a)
print("de/da, de/db, de/dc =", a.grad, b.grad, c.grad)
```

All the numbers are integers, so every value prints without a decimal point.

## Example

The first line is `e = 8` (`ab = −6`, `s = 4`, `e = 4 · 2`).

## After you answer

Check your three final gradients against calculus: `e = a²b + ac`. Why does `a.grad` change sign during the backward pass?
