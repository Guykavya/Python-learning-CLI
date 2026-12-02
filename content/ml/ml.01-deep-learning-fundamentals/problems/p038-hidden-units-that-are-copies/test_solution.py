import numpy as np
import pytest

from conftest import MLP, two_circles
from solution import hidden_copies


def train(net, X, y, lr=0.3, steps=200):
    for _ in range(steps):
        _, grads = net.loss_and_grads(X, y)
        for p, g in zip(net.params(), grads):
            p -= lr * g


def test_counts_units_that_have_a_twin():
    a, b, c = [1.0, 2.0], [0.5, -1.0], [3.0, 3.0]
    W = np.array([a, b, a, c, b]).T                        # columns: a, b, a, c, b
    assert hidden_copies(W) == 4, (
        "columns a, b, a, c, b: the two a's and the two b's have a twin, c does not, so 4. A unit is a column of W "
        "(W has shape (inputs, hidden units)); compare columns, not rows.")


def test_all_different_and_all_equal():
    assert hidden_copies(np.eye(3)) == 0, "three different columns: no copies."
    assert hidden_copies(np.full((4, 6), 0.1)) == 6, "six identical columns: every unit has a twin, so 6."
    assert hidden_copies(np.ones((3, 1))) == 0, "a single unit cannot be a copy of itself."


def test_the_bias_is_part_of_the_unit():
    W = np.array([[1.0, 1.0], [2.0, 2.0]])
    assert hidden_copies(W) == 2, "equal columns and no bias given: 2 copies."
    assert hidden_copies(W, b=np.array([0.0, 0.5])) == 0, (
        "the columns are equal but the biases differ, so the units compute different things: 0 copies.")
    assert hidden_copies(W, b=np.array([0.5, 0.5])) == 2, "equal columns and equal biases: 2 copies."


def test_tolerance():
    W = np.array([[1.0, 1.0 + 1e-12, 1.0 + 1e-6]])
    assert hidden_copies(W) == 2, "a difference of 1e-12 is within the default tol 1e-9: those two are copies."
    assert hidden_copies(W, tol=1e-5) == 3, "with tol 1e-5 all three count as copies."
    assert hidden_copies(W, tol=0.0) == 0, "with tol 0 only exactly equal units count."


def test_bad_shape_raises():
    with pytest.raises(ValueError):
        hidden_copies(np.ones(5))


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_constant_init_stays_a_copy_after_training(seed):
    X, y = two_circles(200, seed)
    net = MLP([2, 16, 2], act="tanh", init="const", seed=seed)
    train(net, X, y)
    assert hidden_copies(net.W[0], net.b[0]) == 16, (
        "after training from a constant initialisation every hidden unit has received the same gradient, so all 16 are "
        "still copies. If you count fewer, check that you compare COLUMNS of W (one per hidden unit).")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_random_init_has_no_copies(seed):
    X, y = two_circles(200, seed)
    net = MLP([2, 16, 2], act="tanh", init="he", seed=seed)
    train(net, X, y)
    assert hidden_copies(net.W[0], net.b[0]) == 0, "random initialisation breaks the symmetry: no two hidden units are copies."
