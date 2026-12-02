import math

import pytest

from solution import Value


# Helpers that work on a Value AND on a plain float, so one expression gives both the autograd result and the
# finite-difference reference.
def tanh(v): return v.tanh() if isinstance(v, Value) else math.tanh(v)
def exp(v): return v.exp() if isinstance(v, Value) else math.exp(v)
def log(v): return v.log() if isinstance(v, Value) else math.log(v)
def relu(v): return v.relu() if isinstance(v, Value) else max(0.0, v)


EXPRESSIONS = [
    ("a ** 3", lambda a, b: a ** 3, "__pow__: d(a**k)/da = k * a**(k-1)"),
    ("a ** -1.5", lambda a, b: a ** -1.5, "__pow__ with a negative, fractional k"),
    ("tanh(a * b)", lambda a, b: tanh(a * b), "tanh: derivative 1 - tanh(x)**2 (use the OUTPUT t)"),
    ("exp(a) * b", lambda a, b: exp(a) * b, "exp: the derivative of e**x is e**x"),
    ("log(a) + log(b * b)", lambda a, b: log(a) + log(b * b), "log: derivative 1/x of the INPUT"),
    ("relu(a - b) + relu(b - a)", lambda a, b: relu(a - b) + relu(b - a), "relu: gradient 1 where the output > 0, else 0"),
    ("a - b", lambda a, b: a - b, "__sub__: a - b = a + (-b), so db = -1"),
    ("a / b", lambda a, b: a / b, "__truediv__: a / b = a * b**-1"),
    ("2 - a / 3", lambda a, b: 2 - a / 3, "__rsub__ (number - Value) and division by a number"),
    ("1 / (1 + exp(-a)) * b", lambda a, b: 1 / (1 + exp(-a)) * b, "__rtruediv__, __radd__, __neg__: a sigmoid by hand"),
    ("2 * a + 3 * b * b", lambda a, b: 2 * a + 3 * b * b, "__rmul__ (number * Value)"),
    ("(a * b).tanh() + (a - b).relu() * 0.5 + (a**2 + 1) ** -1", lambda a, b: tanh(a * b) + relu(a - b) * 0.5 + (a ** 2 + 1.0) ** -1,
     "the chapter's mixed expression"),
]


@pytest.mark.parametrize("a0, b0", [(0.7, 1.3), (1.9, 0.4), (0.3, 2.2)])
@pytest.mark.parametrize("name, fn, hint", EXPRESSIONS, ids=[e[0] for e in EXPRESSIONS])
def test_value_and_gradients_match_finite_differences(name, fn, hint, a0, b0):
    a, b = Value(a0), Value(b0)
    out = fn(a, b)
    assert isinstance(out, Value), f"{name}: the result must be a Value, got {type(out).__name__}. Hint: {hint}."
    assert out.data == pytest.approx(fn(a0, b0), rel=1e-12), f"{name}: wrong value {out.data}. Hint: {hint}."
    out.backward()
    eps = 1e-6
    num_a = (fn(a0 + eps, b0) - fn(a0 - eps, b0)) / (2 * eps)
    num_b = (fn(a0, b0 + eps) - fn(a0, b0 - eps)) / (2 * eps)
    assert a.grad == pytest.approx(num_a, rel=1e-6, abs=1e-8), f"{name}: d/da = {a.grad}, finite differences {num_a:.8f}. Hint: {hint}."
    assert b.grad == pytest.approx(num_b, rel=1e-6, abs=1e-8), f"{name}: d/db = {b.grad}, finite differences {num_b:.8f}. Hint: {hint}."


def test_numbers_on_the_left():
    v = Value(4.0)
    for name, got, want in [("2 + v", 2 + v, 6.0), ("2 * v", 2 * v, 8.0), ("2 - v", 2 - v, -2.0), ("2 / v", 2 / v, 0.5)]:
        assert isinstance(got, Value) and got.data == want, (
            f"{name} must give a Value with data {want}. Python calls v.__radd__ / __rmul__ / __rsub__ / __rtruediv__ "
            "when the number is on the left.")


def test_relu_gradient_is_zero_on_the_negative_side():
    a = Value(-2.0)
    out = a.relu() * 3
    out.backward()
    assert out.data == 0.0 and a.grad == 0.0, "relu(-2) = 0 and its gradient is 0: no gradient flows through a unit that is off."


def test_new_operations_keep_the_graph():
    a = Value(0.5)
    for op in ("tanh", "exp", "log", "relu"):
        out = getattr(a, op)()
        assert a in out._prev, f"{op}() must record its input in _prev, or backward() never reaches it."
