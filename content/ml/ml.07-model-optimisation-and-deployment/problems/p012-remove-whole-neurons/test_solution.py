import copy

import torch
from torch import nn

from solution import prune_neurons


def make_model(h1=12, h2=7):
    torch.manual_seed(3)
    m = nn.Sequential(nn.Linear(6, h1), nn.ReLU(), nn.Linear(h1, h2), nn.ReLU(), nn.Linear(h2, 4)).eval()
    with torch.no_grad():
        m[0].weight.mul_(torch.arange(1, h1 + 1).float().unsqueeze(1))      # row j has norm proportional to (j + 1) (times a random factor)
    return m


def n_params(m):
    return sum(p.numel() for p in m.parameters())


def test_keeping_everything_gives_identical_outputs():
    m = make_model()
    p = prune_neurons(m, 12)
    x = torch.randn(9, 6)
    assert torch.allclose(m(x), p(x), atol=1e-6), "With keep = all hidden units nothing is removed, so the outputs must be identical. Copy weights AND biases of all three layers."
    assert n_params(p) == n_params(m), "Same number of parameters when nothing is pruned."


def test_the_parameter_count_falls_as_computed():
    m = make_model()
    p = prune_neurons(m, 5)
    expected = (6 * 5 + 5) + (5 * 7 + 7) + (7 * 4 + 4)
    assert n_params(p) == expected, f"Keeping 5 of 12 units: layer 1 is 6x5 + 5, layer 2 is 5x7 + 7 (its input shrinks), layer 3 is unchanged: {expected} parameters."
    assert [tuple(l.weight.shape) for l in p if isinstance(l, nn.Linear)] == [(5, 6), (7, 5), (4, 7)], "Weights are (out, in): (5, 6), (7, 5), (4, 7). Remove ROWS of layer 1 and the matching COLUMNS of layer 2."


def test_the_kept_units_are_those_with_the_largest_incoming_norm():
    m = make_model()
    norms = m[0].weight.norm(dim=1)
    top = norms.argsort(descending=True)[:4].sort().values
    p = prune_neurons(m, 4)
    assert torch.equal(p[0].weight, m[0].weight[top]), f"Keep the rows of layer 1 with the largest norms ({top.tolist()}), in their original order."
    assert torch.equal(p[0].bias, m[0].bias[top]), "The bias of a kept unit goes with it."
    assert torch.equal(p[2].weight, m[2].weight[:, top]), "Layer 2 loses the same units as columns (its inputs)."


def test_output_equals_the_original_with_the_removed_units_silenced():
    m = make_model()
    keep = 4
    top = m[0].weight.norm(dim=1).argsort(descending=True)[:keep]
    silenced = copy.deepcopy(m)
    mask = torch.zeros(12)
    mask[top] = 1.0
    with torch.no_grad():
        silenced[2].weight.mul_(mask)            # the removed units send nothing to layer 2
    p = prune_neurons(m, keep)
    x = torch.randn(10, 6)
    assert torch.allclose(p(x), silenced(x), atol=1e-5), "The pruned model must compute exactly what the original computes when the removed units' outgoing weights are zero. Check that the columns of layer 2 match the kept rows of layer 1."


def test_the_original_is_not_changed_and_the_copy_is_independent():
    m = make_model()
    before = [q.detach().clone() for q in m.parameters()]
    p = prune_neurons(m, 6)
    with torch.no_grad():
        p[0].weight.zero_()
    assert all(torch.equal(a, b) for a, b in zip(before, m.parameters())), "The new model must own its weights: use copy_ (not assignment of the same tensors) and do not touch the original."
