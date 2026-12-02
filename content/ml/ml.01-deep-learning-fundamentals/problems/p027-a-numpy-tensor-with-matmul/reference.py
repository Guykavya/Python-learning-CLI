import numpy as np


def unbroadcast(grad, shape):
    while grad.ndim > len(shape):
        grad = grad.sum(axis=0)
    for ax, n in enumerate(shape):
        if n == 1 and grad.shape[ax] != 1:
            grad = grad.sum(axis=ax, keepdims=True)
    return grad


def log_softmax(z):
    m = z.max(axis=1, keepdims=True)
    return z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))


class Tensor:
    def __init__(self, data, _prev=(), requires_grad=True):
        self.data = np.asarray(data, dtype=float)
        self.grad = np.zeros_like(self.data)
        self._prev, self._backward, self.requires_grad = _prev, (lambda: None), requires_grad

    @staticmethod
    def _wrap(o):
        return o if isinstance(o, Tensor) else Tensor(o, requires_grad=False)

    def __add__(self, o):
        o = Tensor._wrap(o)
        out = Tensor(self.data + o.data, (self, o))

        def _b():
            self.grad += unbroadcast(out.grad, self.data.shape)
            o.grad += unbroadcast(out.grad, o.data.shape)
        out._backward = _b
        return out

    def __mul__(self, o):
        o = Tensor._wrap(o)
        out = Tensor(self.data * o.data, (self, o))

        def _b():
            self.grad += unbroadcast(out.grad * o.data, self.data.shape)
            o.grad += unbroadcast(out.grad * self.data, o.data.shape)
        out._backward = _b
        return out

    def backward(self):
        order, seen = [], set()

        def build(v):
            if id(v) not in seen:
                seen.add(id(v))
                for p in v._prev:
                    build(p)
                order.append(v)
        build(self)
        self.grad = np.ones_like(self.data)
        for v in reversed(order):
            v._backward()

    # ---- the four operations of this problem ----------------------------------
    def __matmul__(self, o):
        out = Tensor(self.data @ o.data, (self, o))

        def _b():
            self.grad += out.grad @ o.data.T
            o.grad += self.data.T @ out.grad
        out._backward = _b
        return out

    def relu(self):
        out = Tensor(np.maximum(self.data, 0), (self,))

        def _b():
            self.grad += (self.data > 0) * out.grad
        out._backward = _b
        return out

    def sum(self):
        out = Tensor(self.data.sum(), (self,))

        def _b():
            self.grad += np.ones_like(self.data) * out.grad
        out._backward = _b
        return out

    def cross_entropy(self, y):
        ls = log_softmax(self.data)
        n = len(y)
        out = Tensor(-np.mean(ls[np.arange(n), y]), (self,))

        def _b():
            self.grad += (np.exp(ls) - np.eye(self.data.shape[1])[y]) / n * out.grad
        out._backward = _b
        return out
