import math

import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from solution import run_epoch


def constant_model():
    m = nn.Linear(2, 2)
    with torch.no_grad():
        m.weight.zero_(); m.bias.copy_(torch.tensor([1.0, 0.0]))
    return m


def example_loader():
    X = torch.randn(5, 2)
    y = torch.tensor([0, 0, 1, 0, 1])
    return DataLoader(TensorDataset(X, y), batch_size=3)


class Spy(nn.Module):
    """Records the mode and grad setting of every forward call."""
    def __init__(self):
        super().__init__()
        self.lin = nn.Linear(2, 3)
        self.calls = []

    def forward(self, x):
        self.calls.append((self.training, torch.is_grad_enabled()))
        return self.lin(x)


def test_example_weighted_mean_and_accuracy():
    loss, acc = run_epoch(constant_model(), example_loader(), nn.CrossEntropyLoss())
    want = (3 * math.log(1 + math.exp(-1)) + 2 * math.log(1 + math.e)) / 5
    assert isinstance(loss, float) and isinstance(acc, float), "return two Python floats: use .item() and plain division."
    assert abs(loss - 0.7300) > 1e-3 or abs(loss - want) < 1e-4, (
        f"got {loss:.4f}, the mean of the BATCH means: weight each batch's loss by its size (loss.item() * len(yb)) and divide by N.")
    assert abs(loss - want) < 1e-4, f"mean loss per example should be {want:.4f}, got {loss:.4f}."
    assert abs(acc - 0.6) < 1e-9, f"the model always predicts class 0, so accuracy is 3/5 = 0.6, got {acc}: compare logits.argmax(1) with yb."


def test_evaluation_mode_no_grad_no_update():
    torch.manual_seed(0)
    m = Spy()
    w0 = m.lin.weight.detach().clone()
    loader = DataLoader(TensorDataset(torch.randn(10, 2), torch.randint(0, 3, (10,))), batch_size=4)
    run_epoch(m, loader, nn.CrossEntropyLoss())
    assert len(m.calls) == 3, f"10 examples in batches of 4 is 3 forward calls, got {len(m.calls)}."
    assert all(not tr for tr, _ in m.calls), "evaluation must run in eval mode: call model.eval() when optimizer is None."
    assert all(not g for _, g in m.calls), "evaluation must not record a graph: wrap it in torch.no_grad()."
    assert torch.equal(m.lin.weight, w0), "evaluation changed the weights: no step without an optimizer."


def test_training_mode_and_matches_a_manual_loop():
    torch.manual_seed(1)
    X, y = torch.randn(12, 2), torch.randint(0, 3, (12,))
    m = Spy()
    m.eval()
    ref = Spy(); ref.load_state_dict(m.state_dict())
    opt = torch.optim.SGD(m.parameters(), lr=0.5)
    ref_opt = torch.optim.SGD(ref.parameters(), lr=0.5)
    lf = nn.CrossEntropyLoss()
    loss, acc = run_epoch(m, DataLoader(TensorDataset(X, y), batch_size=5), lf, opt)
    assert all(tr and g for tr, g in m.calls), "training must run in train mode with gradients on: call model.train()."
    total = 0.0
    for i in range(0, 12, 5):
        xb, yb = X[i:i + 5], y[i:i + 5]
        ref_opt.zero_grad()
        l = lf(ref(xb), yb)
        l.backward()
        ref_opt.step()
        total += l.item() * len(yb)
    assert torch.allclose(m.lin.weight, ref.lin.weight, atol=1e-6), (
        "after one training epoch the weights differ from zero_grad -> forward -> loss -> backward -> step per batch. "
        "Did you forget zero_grad (gradients then accumulate across batches) or step?")
    assert abs(loss - total / 12) < 1e-5, f"training loss should be the per-example mean of the losses BEFORE each step, {total / 12:.4f}, got {loss:.4f}."


def test_training_reduces_loss():
    torch.manual_seed(2)
    X = torch.randn(64, 2)
    y = (X[:, 0] > 0).long()
    m = nn.Linear(2, 2)
    opt = torch.optim.SGD(m.parameters(), lr=0.5)
    loader = DataLoader(TensorDataset(X, y), batch_size=16)
    first = run_epoch(m, loader, nn.CrossEntropyLoss())[0]
    for _ in range(5):
        run_epoch(m, loader, nn.CrossEntropyLoss(), opt)
    last, acc = run_epoch(m, loader, nn.CrossEntropyLoss())
    assert last < first * 0.8 and acc > 0.85, f"five training epochs on an easy problem should lower the loss ({first:.3f} -> {last:.3f}) and reach accuracy > 0.85 (got {acc:.2f})."
