import numpy as np

from solution import forward


def relu(z):
    return np.maximum(z, 0.0)


def hand_net():
    W1 = np.array([[1.0, -1.0], [0.5, 1.0]])
    b1 = np.array([0.0, -0.5])
    W2 = np.array([[1.0], [-2.0]])
    b2 = np.array([0.5])
    return [(W1, b1), (W2, b2)]


def random_net(sizes, seed):
    r = np.random.default_rng(seed)
    return [(r.normal(0, 0.5, (a, b)), r.normal(0, 0.1, b)) for a, b in zip(sizes[:-1], sizes[1:])]


def test_hand_worked_example():
    X = np.array([[1.0, 2.0], [-1.0, 1.0]])
    out = forward(X, hand_net(), relu)
    assert np.shape(out) == (2, 1), f"output shape should be (N, d_out) = (2, 1), got {np.shape(out)}: keep the batch rows."
    assert abs(out[0, 0] - 1.5) < 1e-12, f"row 0 should give 1.5, got {out[0, 0]}: Z = A @ W + b for each layer, in order."
    assert out[1, 0] > -2.75, (
        f"row 1 should give -2.5, got {out[1, 0]}: the hidden pre-activation -0.5 must go through ReLU (becomes 0) "
        "before the next layer. Did you skip the activation on the hidden layer?")
    assert abs(out[1, 0] - (-2.5)) < 1e-12, (
        f"row 1 should give -2.5, got {out[1, 0]}: the LAST layer has no activation (ReLU would turn -2.5 into 0).")


def test_default_activation_is_tanh():
    X = np.array([[1.0, -2.0]])
    W1 = np.array([[0.5, -1.0], [0.25, 0.75]]); b1 = np.array([0.1, -0.2])
    W2 = np.array([[1.5], [-0.5]]); b2 = np.array([0.3])
    out = forward(X, [(W1, b1), (W2, b2)])
    expected = np.tanh(X @ W1 + b1) @ W2 + b2
    assert np.allclose(out, expected, atol=1e-12), (
        f"with no act given the hidden layers use tanh; expected {expected.ravel()}, got {np.ravel(out)} (chapter 2.2 gives 0.94501).")


def test_batch_equals_rows_stacked():
    params = random_net([4, 6, 3], seed=0)
    X = np.random.default_rng(1).normal(size=(5, 4))
    batch = forward(X, params, np.tanh)
    rows = np.vstack([forward(X[i:i + 1], params, np.tanh) for i in range(5)])
    assert np.shape(batch) == (5, 3), f"5 examples through a [4, 6, 3] network give shape (5, 3), got {np.shape(batch)}."
    assert np.allclose(batch, rows, atol=1e-12), (
        "the batch result differs from the rows one by one: rows are examples, so use A @ W (not W @ A) and add b to every row.")


def test_three_layers_and_one_layer():
    params = random_net([3, 5, 4, 2], seed=2)
    X = np.random.default_rng(3).normal(size=(7, 3))
    (W1, b1), (W2, b2), (W3, b3) = params
    expected = np.tanh(np.tanh(X @ W1 + b1) @ W2 + b2) @ W3 + b3
    out = forward(X, params, np.tanh)
    assert np.shape(out) == (7, 2), f"a [3, 5, 4, 2] network gives shape (7, 2), got {np.shape(out)}: loop over every layer in params."
    assert np.allclose(out, expected, atol=1e-12), (
        "a 3-layer network is wrong: apply the activation after layers 1 and 2, and none after layer 3.")
    one = forward(X, params[:1], np.tanh)
    assert np.allclose(one, X @ W1 + b1, atol=1e-12), (
        "with ONE layer that layer is also the last one, so the output is X @ W + b with no activation.")


def test_inputs_not_changed():
    params = random_net([3, 4, 2], seed=4)
    copies = [(W.copy(), b.copy()) for W, b in params]
    X = np.random.default_rng(5).normal(size=(4, 3)); X0 = X.copy()
    forward(X, params, relu)
    assert np.array_equal(X, X0), "forward changed X: build new arrays (A = A @ W + b) instead of writing into X."
    for (W, b), (W0, b0) in zip(params, copies):
        assert np.array_equal(W, W0) and np.array_equal(b, b0), "forward changed a weight or bias: a forward pass only reads them."
