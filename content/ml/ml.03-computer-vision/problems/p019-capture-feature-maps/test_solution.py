import pytest
import torch
from torch import nn

from solution import feature_maps


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(nn.Conv2d(1, 4, 3, padding=1), nn.BatchNorm2d(4), nn.ReLU(), nn.MaxPool2d(2),
                                      nn.Conv2d(4, 8, 3, padding=1), nn.ReLU())
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(8, 3))

    def forward(self, x):
        return self.head(self.features(x))


def hooks_left(model):
    return sum(len(m._forward_hooks) for m in model.modules())


def test_shapes_of_inner_layers():
    torch.manual_seed(0)
    m, x = Net().eval(), torch.randn(2, 1, 8, 8)
    for name, want in [("features.0", (2, 4, 8, 8)), ("features.3", (2, 4, 4, 4)), ("features.4", (2, 8, 4, 4)), ("head.1", (2, 8)), ("head.2", (2, 3))]:
        got = feature_maps(m, x, name)
        assert tuple(got.shape) == want, f"the output of {name!r} should have shape {want}, got {tuple(got.shape)}."


def test_values_are_the_layer_output_without_graph():
    torch.manual_seed(1)
    m, x = Net().eval(), torch.randn(3, 1, 8, 8)
    got = feature_maps(m, x, "features.3")
    with torch.no_grad():
        want = m.features[:4](x)
    assert torch.allclose(got, want, atol=1e-6), "return the output of exactly the named module (here after the MaxPool2d)."
    assert not got.requires_grad, "the captured maps must not carry a graph: run the model under torch.no_grad()."


def test_hook_is_removed_and_mode_kept():
    torch.manual_seed(2)
    m, x = Net(), torch.randn(2, 1, 8, 8)
    m.train()
    feature_maps(m, x, "features.2")
    assert hooks_left(m) == 0, "the forward hook is still registered after the call: keep the handle and call handle.remove()."
    assert m.training, "feature_maps must not switch the model to eval mode (or leave it in another mode)."
    m.eval()
    feature_maps(m, x, "features.2")
    assert not m.training, "feature_maps must not switch an eval-mode model to train mode."


def test_hook_removed_even_when_the_forward_pass_fails():
    m = Net()
    with pytest.raises(RuntimeError):
        feature_maps(m, torch.randn(2, 3, 8, 8), "features.4")          # 3 channels: the first conv raises
    assert hooks_left(m) == 0, "when model(x) raises, the hook must still be removed: put handle.remove() in a finally block."


def test_unknown_name_lists_the_valid_names():
    m = Net()
    with pytest.raises(KeyError) as info:
        feature_maps(m, torch.randn(1, 1, 8, 8), "conv1")
    msg = str(info.value)
    for name in ("features.0", "features.4", "head.2"):
        assert name in msg, f"the KeyError message should list the valid names (missing {name!r}); got: {msg}"
    assert hooks_left(m) == 0, "no hook may be left behind after a KeyError."
