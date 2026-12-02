# Overwrite instead of accumulate

Chapter section 7.2 and "Try it" 7.6 (2). A classmate's `Value` engine writes gradients with `=` instead of `+=`. The program below
can run in either mode (`ACC = False` is the bug, `ACC = True` the fix) and computes `y = x·x + x` at `x = 3`, whose true derivative
is `2x + 1 = 7`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
ACC = False

def give(v, amount):
    v.grad = v.grad + amount if ACC else amount        # the fix: +=   the bug: =

class Value:
    def __init__(self, data, label, _prev=()):
        self.data, self.grad, self.label = data, 0, label
        self._prev, self._backward = _prev, (lambda: None)

    def __add__(self, other):
        out = Value(self.data + other.data, "?", (self, other))
        def _backward():
            give(self, out.grad)
            give(other, out.grad)
        out._backward = _backward
        return out

    def __mul__(self, other):
        out = Value(self.data * other.data, "?", (self, other))
        def _backward():
            give(self, other.data * out.grad)
            give(other, self.data * out.grad)
        out._backward = _backward
        return out

    def backward(self, x):
        order, seen = [], set()
        def build(v):
            if v not in seen:
                seen.add(v)
                for p in v._prev:
                    build(p)
                order.append(v)
        build(self)
        self.grad = 1
        for v in reversed(order):
            v._backward()
            print(f"  after {v.label}: x.grad = {x.grad}")

def make():
    x = Value(3, "x")
    m = x * x; m.label = "m"
    y = m + x; y.label = "y"
    return x, y

for ACC in (False, True):
    print("ACC =", ACC)
    x, y = make()
    y.backward(x)
    print("dy/dx =", x.grad)

print("ACC = True, backward twice on the same graph")
x, y = make()
y.backward(x)
y.backward(x)
print("dy/dx =", x.grad)
```

Notes: `give` reads the **global** `ACC`, which the `for` loop changes. `_prev` is a tuple, so `build` visits the inputs in order.
In `x * x`, `self` and `other` are the **same** object.

## Example

The first two lines are `ACC = False` and `  after y: x.grad = 1` (two spaces at the start). Your file has 18 lines.

## After you answer

Why does the bug give 3, and why does the second `backward()` on the same graph give 20 rather than 14?
