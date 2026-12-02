import math


class Value:
    def __init__(self, data, _prev=(), _op=""):
        self.data, self.grad = float(data), 0.0
        self._prev, self._op, self._backward = tuple(_prev), _op, (lambda: None)

    # ---- given (p023) -------------------------------------------------------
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

    def __repr__(self):
        return f"Value(data={self.data}, grad={self.grad})"

    # ---- TODO: new operations, each with its own local derivative ----------
    def __pow__(self, k):          # k is a plain number
        raise NotImplementedError("write __pow__")

    def tanh(self):
        raise NotImplementedError("write tanh")

    def exp(self):
        raise NotImplementedError("write exp")

    def log(self):
        raise NotImplementedError("write log")

    def relu(self):
        raise NotImplementedError("write relu")

    # ---- TODO: build these from the operations above (no new _backward) -----
    def __neg__(self):
        raise NotImplementedError("write __neg__")

    def __sub__(self, other):
        raise NotImplementedError("write __sub__")

    def __rsub__(self, other):     # number - Value
        raise NotImplementedError("write __rsub__")

    def __radd__(self, other):     # number + Value
        raise NotImplementedError("write __radd__")

    def __rmul__(self, other):     # number * Value
        raise NotImplementedError("write __rmul__")

    def __truediv__(self, other):
        raise NotImplementedError("write __truediv__")

    def __rtruediv__(self, other):  # number / Value
        raise NotImplementedError("write __rtruediv__")
