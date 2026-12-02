import numpy as np
import pytest

from solution import unbroadcast


class T:
    """The chapter's Tensor, cut down to +, * and sum. It calls YOUR unbroadcast."""

    def __init__(self, data, _prev=()):
        self.data = np.asarray(data, dtype=float)
        self.grad = np.zeros_like(self.data)
        self._prev, self._backward = _prev, (lambda: None)

    def __add__(self, o):
        out = T(self.data + o.data, (self, o))

        def _b():
            self.grad += unbroadcast(out.grad, self.data.shape)
            o.grad += unbroadcast(out.grad, o.data.shape)
        out._backward = _b
        return out

    def __mul__(self, o):
        out = T(self.data * o.data, (self, o))

        def _b():
            self.grad += unbroadcast(out.grad * o.data, self.data.shape)
            o.grad += unbroadcast(out.grad * self.data, o.data.shape)
        out._backward = _b
        return out

    def sum(self):
        out = T(self.data.sum(), (self,))

        def _b():
            self.grad += np.ones_like(self.data) * out.grad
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


CASES = [((4, 3), (3,)), ((4, 3), (1, 3)), ((4, 3), ()), ((2, 1, 3), (1, 3)), ((2, 5, 3), (5, 1)),
         ((4, 3), (4, 3)), ((4, 3), (4, 1)), ((2, 5, 3), (1, 5, 1)), ((3, 4), (1, 1))]


@pytest.mark.parametrize("gshape, shape", CASES, ids=[f"{g}->{s}" for g, s in CASES])
def test_shape_and_sums(gshape, shape):
    rng = np.random.default_rng(0)
    g = rng.normal(size=gshape)
    out = unbroadcast(g, shape)
    assert np.shape(out) == shape, (
        f"unbroadcast of a {gshape} gradient to {shape} returned shape {np.shape(out)}. Sum the leading axes away first, "
        "then sum with keepdims=True on every axis where shape has a 1.")
    # every input entry gets the sum of the gradients of its copies: check through the adjoint identity
    x = rng.normal(size=shape)
    lhs = float(np.sum(np.broadcast_to(x, gshape) * g))
    rhs = float(np.sum(x * out))
    assert lhs == pytest.approx(rhs, rel=1e-10, abs=1e-10), (
        f"{gshape} -> {shape}: the values are wrong. Each input entry must receive the SUM (not the mean, not one copy) "
        "of the gradients of all its broadcast copies.")


def test_statement_example():
    g = np.arange(12.0).reshape(4, 3)
    assert np.array_equal(unbroadcast(g, (3,)), [18.0, 22.0, 26.0]), "(4, 3) -> (3,) sums the rows: [18, 22, 26]."
    assert np.array_equal(unbroadcast(g, (1, 3)), [[18.0, 22.0, 26.0]]), "(4, 3) -> (1, 3) keeps the axis: [[18, 22, 26]]."
    assert float(unbroadcast(g, ())) == 66.0, "(4, 3) -> () sums everything: 66."
    assert np.array_equal(unbroadcast(g, (4, 1)), [[3.0], [12.0], [21.0], [30.0]]), "(4, 3) -> (4, 1) sums each row, keeping the axis."
    assert unbroadcast(g, (4, 3)) is g or np.array_equal(unbroadcast(g, (4, 3)), g), "same shape: return the gradient unchanged."


def numerical(f, p, eps=1e-6):
    g = np.zeros_like(p)
    for idx in np.ndindex(p.shape):
        old = p[idx]
        p[idx] = old + eps
        lp = f()
        p[idx] = old - eps
        lm = f()
        p[idx] = old
        g[idx] = (lp - lm) / (2 * eps)
    return g


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_gradients_inside_the_tensor_engine(seed):
    rng = np.random.default_rng(seed)
    X = T(rng.normal(size=(4, 3)))
    b = T(rng.normal(size=(3,)))           # a bias row
    c = T(rng.normal(size=(4, 1)))         # a per-row scale
    s = T(rng.normal(size=()))             # a scalar
    W = T(rng.normal(size=(2, 1, 3)))      # a stack of 2 row vectors

    def build():
        return ((((X + b) * c) * s + W) * (X + b)).sum()

    loss = build()
    loss.backward()
    for name, t in [("X (4, 3)", X), ("b (3,)", b), ("c (4, 1)", c), ("s ()", s), ("W (2, 1, 3)", W)]:
        assert t.grad.shape == t.data.shape, f"grad of {name} has shape {t.grad.shape}: unbroadcast must return the input's shape."
        num = numerical(lambda: float(build().data), t.data)
        assert np.allclose(t.grad, num, rtol=1e-6, atol=1e-7), (
            f"the gradient of {name} differs from finite differences (max diff {np.max(np.abs(t.grad - num)):.2e}). "
            "A broadcast input must get the SUM of the gradients of its copies.")
