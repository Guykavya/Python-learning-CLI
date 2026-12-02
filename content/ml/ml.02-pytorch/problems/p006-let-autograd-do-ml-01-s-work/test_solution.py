import math

import torch

from solution import grads


def example():
    params = {"W1": torch.tensor([[0.5, -1.0], [0.25, 0.75]], dtype=torch.float64),
              "b1": torch.tensor([0.1, -0.2], dtype=torch.float64),
              "W2": torch.tensor([[1.5, -0.5], [-0.5, 1.0]], dtype=torch.float64),
              "b2": torch.zeros(2, dtype=torch.float64)}
    X = torch.tensor([[1.0, -2.0]], dtype=torch.float64)
    y = torch.tensor([1])
    return params, X, y


def random_problem(seed, N=7, d=4, h=5, C=3):
    g = torch.Generator().manual_seed(seed)
    params = {"W1": torch.randn(d, h, generator=g, dtype=torch.float64), "b1": torch.randn(h, generator=g, dtype=torch.float64) * 0.1,
              "W2": torch.randn(h, C, generator=g, dtype=torch.float64), "b2": torch.randn(C, generator=g, dtype=torch.float64) * 0.1}
    X = torch.randn(N, d, generator=g, dtype=torch.float64)
    y = torch.randint(0, C, (N,), generator=g)
    return params, X, y


def hand_formula(params, X, y):
    """ml.01: dZ2 = (softmax - onehot) / N, then back through the layers."""
    H = torch.tanh(X @ params["W1"] + params["b1"])
    Z2 = H @ params["W2"] + params["b2"]
    P = torch.softmax(Z2, dim=1)
    N = len(X)
    loss = -torch.log(P[torch.arange(N), y]).mean().item()
    dZ2 = (P - torch.nn.functional.one_hot(y, Z2.shape[1]).double()) / N
    dW2 = H.T @ dZ2
    db2 = dZ2.sum(0)
    dZ1 = (dZ2 @ params["W2"].T) * (1 - H ** 2)
    return loss, {"W1": X.T @ dZ1, "b1": dZ1.sum(0), "W2": dW2, "b2": db2}


def test_example_by_hand():
    params, X, y = example()
    loss, g = grads(params, X, y)
    want_loss, want = hand_formula(params, X, y)
    assert isinstance(loss, float), f"loss must be a Python float, got {type(loss).__name__}: use loss.item()."
    assert abs(loss - want_loss) < 1e-10, (
        f"loss should be {want_loss:.6f}, got {loss}: logits = tanh(X @ W1 + b1) @ W2 + b2, then F.cross_entropy (mean over the batch).")
    assert set(g) == {"W1", "b1", "W2", "b2"}, f"the gradient dict must have the keys W1, b1, W2, b2; got {sorted(g)}."
    assert torch.allclose(g["b2"], want["b2"], atol=1e-10), (
        f"dL/db2 should be softmax minus one-hot = {want['b2'].tolist()}, got {g['b2'].tolist()}: did backward() run on the loss?")


def test_all_gradients_match_hand_formula():
    for seed in (0, 1, 2):
        params, X, y = random_problem(seed)
        loss, g = grads(params, X, y)
        want_loss, want = hand_formula(params, X, y)
        assert abs(loss - want_loss) < 1e-10, f"seed {seed}: the loss should be the MEAN cross-entropy {want_loss:.6f}, got {loss}."
        for k in ("W1", "b1", "W2", "b2"):
            assert tuple(g[k].shape) == tuple(params[k].shape), f"gradient of {k} must have shape {tuple(params[k].shape)}, got {tuple(g[k].shape)}."
            assert torch.allclose(g[k], want[k], atol=1e-10), (
                f"seed {seed}: the gradient of {k} differs from the hand formula. Use the mean cross-entropy and tanh exactly as stated; "
                "if only W1/b1 are wrong, check that the hidden layer is tanh.")


def test_caller_tensors_untouched_and_repeatable():
    params, X, y = random_problem(3)
    before = {k: v.clone() for k, v in params.items()}
    first = grads(params, X, y)[1]
    second = grads(params, X, y)[1]
    for k, v in params.items():
        assert not v.requires_grad, (
            f"params['{k}'] now requires a gradient: work on copies (v.detach().clone().requires_grad_()), not on the caller's tensors.")
        assert v.grad is None, f"params['{k}'].grad was filled: the caller's tensors should stay plain data."
        assert torch.equal(v, before[k]), f"params['{k}'] changed: grads only computes, it does not update."
        assert torch.allclose(first[k], second[k], atol=1e-12), (
            f"a second call gave a different gradient for {k}: gradients accumulate when the same leaf tensors are reused; "
            "make fresh copies on every call.")


def test_loss_is_ln_c_for_zero_weights():
    params, X, y = random_problem(4)
    params = {k: torch.zeros_like(v) for k, v in params.items()}
    loss, g = grads(params, X, y)
    assert abs(loss - math.log(3)) < 1e-10, f"with all weights 0 every class gets probability 1/3, so the loss is ln 3 = 1.0986; got {loss}."
