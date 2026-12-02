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

    # ---- TODO: the four operations of this problem ---------------------------
    def __matmul__(self, o):
        """self (n, k) @ o (k, m). Both are Tensors."""
        raise NotImplementedError("write __matmul__")

    def relu(self):
        raise NotImplementedError("write relu")

    def sum(self):
        """Sum of all entries, a Tensor of shape ()."""
        raise NotImplementedError("write sum")

    def cross_entropy(self, y):
        """self holds logits (N, C); y is an int array (N,). Mean cross-entropy, with the fused backward (softmax - one_hot) / N."""
        raise NotImplementedError("write cross_entropy")
