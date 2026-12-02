import torch
import torch.nn.functional as F
from torch import nn

from solution import param_groups

def conv_block(c_in, c_out, pool=False):
    layers = [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]
    if pool:
        layers.append(nn.MaxPool2d(2))
    return nn.Sequential(*layers)


class SmallCNN(nn.Module):
    """The chapter's SmallCNN (section 4.1): features = two conv blocks; head = global pool, Flatten, Dropout, Linear."""
    def __init__(self, n_classes=10, channels=(16, 32), dropout=0.2):
        super().__init__()
        c1, c2 = channels
        self.features = nn.Sequential(conv_block(1, c1, pool=True), conv_block(c1, c2))
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(dropout), nn.Linear(c2, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


class WithScale(SmallCNN):
    """A model with one extra parameter outside features and head."""
    def __init__(self):
        super().__init__(channels=(8, 16))
        self.scale = nn.Parameter(torch.ones(1))

    def forward(self, x):
        return super().forward(x) * self.scale


def ids(params):
    return {id(p) for p in params}


def check_partition(model, groups):
    trainable = ids(p for p in model.parameters() if p.requires_grad)
    seen = []
    for g in groups:
        assert isinstance(g["params"], list), "each group's 'params' must be a list (the test calls len() on it)."
        seen += [id(p) for p in g["params"]]
    assert len(seen) == len(set(seen)), "a parameter appears in two groups: every trainable parameter belongs to exactly one."
    assert set(seen) == trainable, (
        f"the groups hold {len(set(seen))} parameter tensors, the model has {len(trainable)} trainable ones. Include every trainable "
        "parameter (also those outside features and head) and leave out frozen ones.")


def test_two_groups_in_order():
    torch.manual_seed(0)
    m = SmallCNN(channels=(32, 64))
    groups = param_groups(m, 1e-4, 1e-2)
    assert [g["lr"] for g in groups] == [1e-4, 1e-2], f"expected learning rates [1e-4, 1e-2] (body first), got {[g['lr'] for g in groups]}."
    assert [len(g["params"]) for g in groups] == [6, 2], f"the chapter's model has 6 body and 2 head tensors, got {[len(g['params']) for g in groups]}."
    assert ids(groups[1]["params"]) == ids(m.head.parameters()), "the second group must hold exactly the head's parameters."
    check_partition(m, groups)


def test_frozen_parameters_are_left_out():
    m = SmallCNN()
    for p in m.features[0].parameters():
        p.requires_grad_(False)
    groups = param_groups(m, 1e-4, 1e-2)
    check_partition(m, groups)
    for p in m.features[0].parameters():
        assert all(id(p) not in ids(g["params"]) for g in groups), "a frozen parameter must not be in any group."


def test_fully_frozen_body_gives_one_group():
    m = SmallCNN()
    m.features.requires_grad_(False)
    groups = param_groups(m, 1e-4, 1e-2)
    assert len(groups) == 1 and groups[0]["lr"] == 1e-2, "with the whole body frozen only the head group (lr_head) is left; drop the empty one."
    check_partition(m, groups)


def test_parameters_outside_features_and_head_are_body():
    m = WithScale()
    groups = param_groups(m, 1e-4, 1e-2)
    check_partition(m, groups)
    assert id(m.scale) in ids(groups[0]["params"]), "model.scale is not in the head, so it belongs to the body group."


def test_rates_take_effect_in_an_optimiser():
    torch.manual_seed(1)
    m = SmallCNN()
    body_before = m.features[0][0].weight.detach().clone()
    head_before = m.head[-1].weight.detach().clone()
    opt = torch.optim.AdamW(param_groups(m, 0.0, 1e-2))
    x, y = torch.randn(8, 1, 8, 8), torch.randint(0, 10, (8,))
    m.train()
    opt.zero_grad()
    F.cross_entropy(m(x), y).backward()
    opt.step()
    assert torch.equal(body_before, m.features[0][0].weight), "with lr_body = 0 the body must not move."
    assert not torch.equal(head_before, m.head[-1].weight), "with lr_head = 1e-2 the head must move."
