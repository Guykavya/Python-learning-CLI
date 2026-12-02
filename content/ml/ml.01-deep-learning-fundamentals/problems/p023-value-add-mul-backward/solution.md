## Approach

Every operation creates a node that remembers its inputs (`_prev`) and a closure `_backward` that applies the chain rule locally:
`input.grad += local_derivative · out.grad`. `backward()` must call these closures so that each node runs only after all of its users
have added their contributions: that is reverse topological order. A depth-first search that appends a node after its inputs builds a
topological order; the `seen` set makes every node appear once, even in diamond-shaped graphs.

## Code

```python
class Value:
    def __init__(self, data, _prev=(), _op=""):
        self.data, self.grad = float(data), 0.0
        self._prev, self._op, self._backward = tuple(_prev), _op, (lambda: None)

    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), "+")
        def _backward():
            self.grad += out.grad
            other.grad += out.grad
        out._backward = _backward
        return out

    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), "*")
        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _backward
        return out

    def backward(self):
        order, seen = [], set()
        def build(v):
            if v not in seen:
                seen.add(v)
                for p in v._prev:
                    build(p)
                order.append(v)
        build(self)
        self.grad = 1.0
        for v in reversed(order):
            v._backward()
```

## Cost

`O(nodes + edges)` for the order and one `_backward` call per node: the same order of work as computing the expression. The recursive
`build` reaches Python's recursion limit (about 1,000) on very long chains; an explicit stack avoids that.

## Another way

Count, for each node, how many nodes use it; start from the output and release a node into a "ready" list when its count drops to 0
(Kahn's algorithm). It gives the same result without recursion.
