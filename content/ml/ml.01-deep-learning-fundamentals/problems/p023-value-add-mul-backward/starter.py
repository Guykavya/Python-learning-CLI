class Value:
    def __init__(self, data, _prev=(), _op=""):
        self.data, self.grad = float(data), 0.0
        self._prev, self._op, self._backward = tuple(_prev), _op, (lambda: None)

    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), "+")
        # TODO: set out._backward so that it pushes out.grad to self and other
        return out

    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), "*")
        # TODO: set out._backward (local derivatives: the other factor's data)
        return out

    def backward(self):
        # TODO: topological order, output grad = 1, then _backward in reverse order
        self.grad = 1.0

    def __repr__(self):
        return f"Value(data={self.data}, grad={self.grad})"
