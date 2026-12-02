import torch
from torch import nn

from solution import accumulate_grads


def mlp(seed):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(5, 8), nn.Tanh(), nn.Linear(8, 3)).double()


def big_batch_grads(model, lf, X, y):
    model.zero_grad()
    loss = lf(model(X), y)
    loss.backward()
    g = [p.grad.clone() for p in model.parameters()]
    model.zero_grad()
    return loss.item(), g


def data(seed, n=24):
    g = torch.Generator().manual_seed(seed)
    return torch.randn(n, 5, generator=g, dtype=torch.float64), torch.randint(0, 3, (n,), generator=g)


def test_equals_one_big_batch():
    for k in (2, 3, 4, 6):
        model, lf = mlp(k), nn.CrossEntropyLoss()
        X, y = data(k)
        want_loss, want = big_batch_grads(model, lf, X, y)
        loss = accumulate_grads(model, lf, X, y, k)
        got = [p.grad for p in model.parameters()]
        ratio = (got[0] / want[0]).flatten()
        assert not torch.allclose(ratio, torch.full_like(ratio, float(k)), atol=1e-6), (
            f"k={k}: the accumulated gradient is exactly {k} times too large: divide each micro-batch loss by k "
            "(each mean loss already averages its own micro-batch).")
        for i, (a, b) in enumerate(zip(got, want)):
            assert torch.allclose(a, b, atol=1e-10), f"k={k}: parameter {i}'s accumulated gradient differs from the big-batch gradient."
        assert isinstance(loss, float) and abs(loss - want_loss) < 1e-10, (
            f"k={k}: return the total loss {want_loss:.6f} (the sum of loss / k over micro-batches) as a float, got {loss}.")


def test_stale_gradients_cleared_first():
    model, lf = mlp(0), nn.CrossEntropyLoss()
    X, y = data(1)
    _, want = big_batch_grads(model, lf, X, y)
    for p in model.parameters():
        p.grad = torch.full_like(p, 5.0)
    accumulate_grads(model, lf, X, y, 4)
    for a, b in zip((p.grad for p in model.parameters()), want):
        assert torch.allclose(a, b, atol=1e-10), "old gradients were still in .grad: call model.zero_grad() before accumulating."


def test_k_forward_calls_on_micro_batches():
    model, lf = mlp(2), nn.CrossEntropyLoss()
    X, y = data(2)
    sizes = []
    h = model.register_forward_hook(lambda m, inp, out: sizes.append(inp[0].shape[0]))
    accumulate_grads(model, lf, X, y, 4)
    h.remove()
    assert sizes == [6, 6, 6, 6], (
        f"expected 4 forward calls on micro-batches of 6, got batch sizes {sizes}: the point of accumulation is that the "
        "whole batch never goes through the model at once.")


def test_mse_regression_and_no_step():
    torch.manual_seed(3)
    model = nn.Linear(4, 1).double()
    lf = nn.MSELoss()
    X = torch.randn(12, 4, dtype=torch.float64)
    y = torch.randn(12, 1, dtype=torch.float64)
    w0 = model.weight.detach().clone()
    _, want = big_batch_grads(model, lf, X, y)
    accumulate_grads(model, lf, X, y, 3)
    assert torch.equal(model.weight.detach(), w0), "accumulate_grads must not change the weights: no optimizer step."
    assert torch.allclose(model.weight.grad, want[0], atol=1e-10), "with MSELoss too, the accumulated gradient must equal the big batch's."
