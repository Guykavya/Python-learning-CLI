import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from solution import preflight

C = 10


def data(seed=0, n=256, d=20):
    g = torch.Generator().manual_seed(seed)
    return torch.randn(n, d, generator=g), torch.randint(0, C, (n,), generator=g)


def mlp(seed=0):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(20, 32), nn.ReLU(), nn.Linear(32, C))


def loader(X, y, shuffle=True, seed=0):
    return DataLoader(TensorDataset(X, y), batch_size=32, shuffle=shuffle, generator=torch.Generator().manual_seed(seed))


class Detached(nn.Module):
    def __init__(self):
        super().__init__()
        torch.manual_seed(0)
        self.l1, self.l2 = nn.Linear(20, 32), nn.Linear(32, C)

    def forward(self, x):
        return self.l2(torch.relu(self.l1(x)).detach())


def check(flags, want, story):
    assert isinstance(flags, list), f"preflight must return a list of flag names, got {type(flags).__name__}."
    assert sorted(flags) == sorted(want), f"{story}: expected exactly {sorted(want)}, got {sorted(flags)}."


def test_healthy_setup_gives_no_flags():
    for seed in (0, 1, 2):
        X, y = data(seed)
        check(preflight(mlp(seed), loader(X, y, seed=seed), C), [], f"healthy MLP (seed {seed})")


def test_label_range_skips_the_loss():
    X, y = data(1)
    check(preflight(mlp(), loader(X, y + 1), C), ["label_range"],
          "labels 1..10 with n_classes=10 (the loss would crash on label 10: check labels first and skip the loss)")
    check(preflight(mlp(), loader(X, y.float()), C), ["label_range"], "float labels")


def test_single_class_batches():
    X, y = data(2)
    idx = y.argsort()
    flags = preflight(mlp(), loader(X[idx], y[idx], shuffle=False), C)
    check(flags, ["single_class"], "data sorted by label without shuffling (first batch holds one class)")


def test_unnormalised_inputs():
    X, y = data(3)
    m = mlp()
    with torch.no_grad():
        m[0].weight.mul_(1 / 50)                       # the model compensates, so ONLY the input statistics are wrong
    check(preflight(m, loader(X * 50, y), C), ["unnormalised"], "inputs multiplied by 50 (std about 50)")
    flags = preflight(mlp(), loader(X + 20, y), C)
    assert "unnormalised" in flags, f"inputs shifted by +20 (mean about 20) must raise unnormalised, got {flags}."


def test_initial_loss_far_from_ln_c():
    X, y = data(4)
    y = torch.where(y == 0, torch.ones_like(y), y)     # no example of class 0
    m = mlp()
    with torch.no_grad():
        m[2].bias.copy_(torch.tensor([30.0] + [0.0] * (C - 1)))
    check(preflight(m, loader(X, y), C), ["initial_loss"], "last bias [30, 0, ...] (initial loss about 30, ln 10 = 2.30)")


def test_no_grad_detected_and_frozen_ok():
    X, y = data(5)
    check(preflight(Detached(), loader(X, y), C), ["no_grad"], "a .detach() after the first layer")
    m = mlp()
    m[0].bias.requires_grad_(False)
    check(preflight(m, loader(X, y), C), [], "a bias frozen on purpose (requires_grad=False) is not a problem")


def test_weights_unchanged_and_grads_cleared():
    X, y = data(6)
    m = mlp()
    before = [p.detach().clone() for p in m.parameters()]
    preflight(m, loader(X, y), C)
    assert all(torch.equal(a, b) for a, b in zip(before, m.parameters())), "preflight changed the weights: no optimiser step."
    assert all(p.grad is None or (p.grad == 0).all() for p in m.parameters()), "clear the gradients at the end with model.zero_grad()."
