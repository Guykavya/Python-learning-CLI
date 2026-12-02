import pytest

from solution import Value


def test_forward_values_and_graph():
    a, b = Value(2.0), Value(-3.0)
    s, p = a + b, a * b
    assert (s.data, p.data) == (-1.0, -6.0), "a + b and a * b must compute -1 and -6 in .data."
    assert set(map(id, s._prev)) == {id(a), id(b)}, "the output's _prev must hold the two inputs (the graph edges)."
    assert (a + 5).data == 7.0 and (a * 0.5).data == 1.0, "a plain number on the right must be wrapped in a Value."


def test_add_and_mul_gradients():
    a, b = Value(2.0), Value(-3.0)
    (a * b).backward()
    assert (a.grad, b.grad) == (-3.0, 2.0), (
        f"for a*b, da = b and db = a: expected (-3, 2), got ({a.grad}, {b.grad}). Each factor gets the OTHER one's data.")
    c, d = Value(4.0), Value(1.5)
    (c + d).backward()
    assert (c.grad, d.grad) == (1.0, 1.0), "for c + d both gradients are 1 * out.grad = 1."


def test_statement_example():
    a, b, c = Value(2.0), Value(-3.0), Value(10.0)
    f = (a * b + c) * (a * b + c)
    f.backward()
    assert f.data == 16.0, "Forward value of (a*b + c)^2 with a=2, b=-3, c=10 is 16.0: check __add__ and __mul__ compute data correctly before backward."
    assert (a.grad, b.grad, c.grad) == (-24.0, 16.0, 8.0), (
        f"expected (-24, 16, 8), got ({a.grad}, {b.grad}, {c.grad}). a, b, c are each used in two branches: "
        "accumulate with +=, never assign with =.")


def test_square_accumulates():
    a = Value(5.0)
    (a * a).backward()
    assert a.grad == 10.0, (
        f"d(a*a)/da = 2a = 10, got {a.grad}. In a*a self and other are the SAME Value: with = the second write "
        "overwrites the first; use +=.")
    x = Value(3.0)
    (x * x + x).backward()
    assert x.grad == 7.0, f"y = x*x + x at x = 3: dy/dx = 2x + 1 = 7, got {x.grad}."


def test_topological_order_matters():
    a = Value(1.5)
    b = a + a              # b = 2a
    c = b * b              # c = 4a^2
    d = c + b              # d = 4a^2 + 2a  ->  dd/da = 8a + 2 = 14
    d.backward()
    assert b.grad == pytest.approx(2 * b.data + 1), (
        f"dd/db = 2b + 1 = {2 * b.data + 1}, got {b.grad}. b reaches d directly AND through c: process c before b "
        "(reverse topological order), so b's gradient is complete before b passes it on.")
    assert a.grad == pytest.approx(14.0), (
        f"dd/da = 8a + 2 = 14, got {a.grad}. A wrong value means b passed its gradient on before c had added its part, or passed it on twice: "
        "visit nodes in reverse topological order, each exactly once.")


def test_each_node_backward_runs_once():
    a, b = Value(2.0), Value(3.0)
    m = a * b
    out = m * m + m * 2.0     # m feeds three products; the graph is a diamond
    out.backward()
    # out = m^2 + 2m, dout/dm = 2m + 2 = 14; da = 14 * b = 42; db = 14 * a = 28
    assert (a.grad, b.grad) == (42.0, 28.0), (
        f"expected (42, 28), got ({a.grad}, {b.grad}). Too large usually means a node's _backward ran more than once: "
        "keep a 'seen' set while building the order.")


def test_long_chain():
    x = Value(1.0)
    y = x
    for _ in range(50):
        y = y * 1.1 + 0.0
    y.backward()
    assert x.grad == pytest.approx(1.1 ** 50), "a chain of 50 multiplications by 1.1 has derivative 1.1**50."
