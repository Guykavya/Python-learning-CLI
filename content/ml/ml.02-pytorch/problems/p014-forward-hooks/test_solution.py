import pytest
import torch
from torch import nn

from solution import activation_stats


def seq():
    torch.manual_seed(0)
    return nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 8), nn.ReLU(), nn.Linear(8, 2))


def no_hooks_left(model):
    return all(len(m._forward_hooks) == 0 for m in model.modules())


def test_names_and_values_match_a_manual_pass():
    model = seq()
    x = torch.randn(32, 4)
    stats = activation_stats(model, x)
    assert sorted(stats) == ["1", "3"], f"expected the two ReLU layers '1' and '3' (names from named_modules), got {sorted(stats)}."
    with torch.no_grad():
        a1 = model[1](model[0](x))
        a3 = model[3](model[2](a1))
    for name, a in (("1", a1), ("3", a3)):
        mean, std = stats[name]
        assert isinstance(mean, float) and isinstance(std, float), f"stats['{name}'] must be two Python floats: use .item()."
        assert abs(mean - a.mean().item()) < 1e-6, f"mean of layer {name} is wrong: use the hook's OUTPUT argument, not its input."
        assert abs(std - a.std().item()) < 1e-6, f"std of layer {name} is wrong: use out.std() (PyTorch's default) on the output."


def test_hooks_removed():
    model = seq()
    activation_stats(model, torch.randn(8, 4))
    assert no_hooks_left(model), "a forward hook is still registered: keep each handle and call handle.remove() before returning."
    activation_stats(model, torch.randn(8, 4))
    assert no_hooks_left(model), "hooks pile up across calls: remove them every time."


def test_nested_names_and_other_layer_type():
    torch.manual_seed(1)
    model = nn.Sequential()
    model.add_module("body", nn.Sequential(nn.Linear(3, 5), nn.Tanh(), nn.Linear(5, 5), nn.Tanh()))
    model.add_module("head", nn.Linear(5, 2))
    stats = activation_stats(model, torch.randn(10, 3), layer_type=nn.Tanh)
    assert sorted(stats) == ["body.1", "body.3"], (
        f"expected the Tanh layers 'body.1' and 'body.3', got {sorted(stats)}: use the names from model.named_modules() and the layer_type argument.")
    lin = activation_stats(model, torch.randn(10, 3), layer_type=nn.Linear)
    assert sorted(lin) == ["body.0", "body.2", "head"], f"with layer_type=nn.Linear expected body.0, body.2, head; got {sorted(lin)}."


def test_no_graph_recorded():
    model = seq()
    seen = []
    h = model[1].register_forward_hook(lambda m, i, o: seen.append(o.requires_grad))
    activation_stats(model, torch.randn(4, 4))
    h.remove()
    assert seen == [False], "the forward pass recorded a graph: run model(x) inside torch.no_grad()."


class Broken(nn.Module):
    def __init__(self):
        super().__init__()
        self.a = nn.Sequential(nn.Linear(2, 2), nn.ReLU())

    def forward(self, x):
        self.a(x)
        raise RuntimeError("boom after the first layer")


def test_hooks_removed_even_when_forward_raises():
    model = Broken()
    with pytest.raises(RuntimeError):
        activation_stats(model, torch.randn(3, 2))
    assert no_hooks_left(model), "the forward pass raised and a hook stayed registered: remove the handles in a finally block."
