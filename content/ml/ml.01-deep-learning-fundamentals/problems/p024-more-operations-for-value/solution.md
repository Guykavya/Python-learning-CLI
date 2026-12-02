## Approach

Every operation needs only its **local** derivative; the chain rule across the graph is already done by `backward()`. So a new
function is five lines, and an operation that can be written with existing ones (subtraction, division, negation) needs no derivative
at all: the graph of `+`, `*` and `**` produces the right gradient automatically. The reflected methods exist because Python asks the
right operand when the left one (an `int` or `float`) does not know how to combine with a `Value`.

## Code

```python
def __pow__(self, k):
    out = Value(self.data ** k, (self,), f"**{k}")
    def _backward():
        self.grad += k * self.data ** (k - 1) * out.grad
    out._backward = _backward
    return out

def tanh(self):
    t = math.tanh(self.data)
    out = Value(t, (self,), "tanh")
    def _backward():
        self.grad += (1 - t ** 2) * out.grad
    out._backward = _backward
    return out

def exp(self):
    e = math.exp(self.data)
    out = Value(e, (self,), "exp")
    def _backward():
        self.grad += e * out.grad
    out._backward = _backward
    return out

def log(self):
    out = Value(math.log(self.data), (self,), "log")
    def _backward():
        self.grad += out.grad / self.data
    out._backward = _backward
    return out

def relu(self):
    out = Value(max(0.0, self.data), (self,), "relu")
    def _backward():
        self.grad += (out.data > 0) * out.grad
    out._backward = _backward
    return out

def __neg__(self): return self * -1
def __sub__(self, other): return self + (-other)
def __rsub__(self, other): return other + (-self)
def __radd__(self, other): return self + other
def __rmul__(self, other): return self * other
def __truediv__(self, other):
    other = other if isinstance(other, Value) else Value(other)
    return self * other ** -1
def __rtruediv__(self, other): return Value(other) * self ** -1
```

## Cost

Each operation adds one node (or two or three for the composed ones); `backward` stays linear in the number of nodes. The composed
versions make slightly bigger graphs than a dedicated `_backward` would.

## Another way

Give `__sub__` and `__truediv__` their own `_backward` (`d(a−b)` = `(1, −1)`, `d(a/b)` = `(1/b, −a/b²)`): fewer nodes, a little more
code, one more place for a sign error. PyTorch does that for speed.
