import torch
from torch import nn

from solution import can_overfit


def batch(seed):
    g = torch.Generator().manual_seed(seed)
    return torch.randn(32, 20, generator=g), torch.randint(0, 10, (32,), generator=g)


def healthy(seed):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(20, 64), nn.ReLU(), nn.Linear(64, 8), nn.ReLU(), nn.Linear(8, 10))


class Detached(nn.Module):
    def __init__(self, seed):
        super().__init__()
        torch.manual_seed(seed)
        self.body = nn.Sequential(nn.Linear(20, 64), nn.ReLU(), nn.Linear(64, 8), nn.ReLU())
        self.head = nn.Linear(8, 10)

    def forward(self, x):
        return self.head(self.body(x).detach())


class SoftmaxFirst(nn.Module):
    def __init__(self, seed):
        super().__init__()
        self.net = healthy(seed)

    def forward(self, x):
        return torch.softmax(self.net(x), dim=1)          # bug: probabilities fed to cross_entropy


def test_healthy_model_overfits():
    for seed in (0, 1, 2):
        xb, yb = batch(seed)
        assert can_overfit(healthy(seed), xb, yb) is True, (
            f"seed {seed}: a healthy network should memorise 32 examples (loss < 0.05) within 200 Adam steps. Check the five "
            "steps (zero_grad, forward, loss, backward, step) and that you train the copy's parameters.")


def test_detached_model_cannot():
    for seed in (0, 1, 2):
        xb, yb = batch(seed)
        assert can_overfit(Detached(seed), xb, yb) is False, (
            f"seed {seed}: with .detach() before the last layer only that layer learns, and the loss stays far above 0.05; "
            "can_overfit must return False. Do you return True without checking the loss?")


def test_softmax_before_loss_cannot():
    xb, yb = batch(3)
    assert can_overfit(SoftmaxFirst(3), xb, yb) is False, (
        "softmax before cross_entropy caps how confident the model can get, so the loss cannot reach 0.05: expect False.")


def test_caller_model_untouched():
    xb, yb = batch(4)
    m = healthy(4)
    m.eval()
    before = [p.detach().clone() for p in m.parameters()]
    can_overfit(m, xb, yb)
    assert all(torch.equal(a, b) for a, b in zip(before, m.parameters())), (
        "the caller's model was trained: work on copy.deepcopy(model) and give its parameters to the optimiser.")
    assert not m.training, "the caller's model mode changed: set train mode on the copy only."
