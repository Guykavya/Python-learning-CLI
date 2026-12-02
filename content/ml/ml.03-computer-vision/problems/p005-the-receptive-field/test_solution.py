import pytest
import torch
from torch import nn

from solution import receptive_field_formula


def build(spec):
    """Each (k, s[, d]) becomes a 1->1 Conv2d with equal positive weights (an average pool is exactly that)."""
    layers = []
    for layer in spec:
        k, s = layer[0], layer[1]
        d = layer[2] if len(layer) > 2 else 1
        conv = nn.Conv2d(1, 1, k, stride=s, dilation=d, bias=False)
        nn.init.constant_(conv.weight, 1.0 / (k * k))
        layers.append(conv)
    return nn.Sequential(*layers)


def measured(spec, size=129):
    x = torch.ones(1, 1, size, size, requires_grad=True)
    out = build(spec)(x)
    out[0, 0, out.shape[2] // 2, out.shape[3] // 2].backward()
    cols = (x.grad[0, 0].abs() > 0).any(dim=0).nonzero().flatten()
    return int(cols.max() - cols.min() + 1)                  # width from the first to the last touched column


STACKS = {
    "one 3x3": ([(3, 1)], 3),
    "3x3, 3x3": ([(3, 1), (3, 1)], 5),
    "3x3, avgpool 2, 3x3": ([(3, 1), (2, 2), (3, 1)], 8),
    "3x3 s2, 3x3 s2, 3x3": ([(3, 2), (3, 2), (3, 1)], 15),
    "5x5, pool, 3x3, pool, 3x3": ([(5, 1), (2, 2), (3, 1), (2, 2), (3, 1)], 20),
    "3x3 dilation 2": ([(3, 1, 2)], 5),
    "dilations 1, 2, 4": ([(3, 1, 1), (3, 1, 2), (3, 1, 4)], 15),
    "7x7 s2, 3x3 s2, 3x3 d2": ([(7, 2), (3, 2), (3, 1, 2)], 27),
}


def test_empty_stack():
    assert receptive_field_formula([]) == 1, "with no layers an output unit is one input pixel: return 1."


@pytest.mark.parametrize("name", list(STACKS))
def test_formula_matches_the_measurement(name):
    spec, hand = STACKS[name]
    m = measured(spec)
    assert m == hand, f"test bug: measured {m} for {name}, hand value {hand}"
    got = receptive_field_formula(spec)
    assert isinstance(got, int), f"return an int, got {type(got).__name__}."
    hint = ""
    if any(len(layer) > 2 for layer in spec):
        hint = " A dilated kernel spans d*(k - 1) + 1 pixels."
    elif any(layer[1] > 1 for layer in spec):
        hint = " Update rf with the OLD jump, then multiply jump by the stride."
    assert got == m, f"{name} {spec}: the measured receptive field is {m}, your formula gives {got}.{hint}"


def test_input_list_is_not_changed():
    spec = [(3, 2), (3, 1, 2)]
    keep = list(spec)
    receptive_field_formula(spec)
    assert spec == keep, "do not modify the list of layers."
