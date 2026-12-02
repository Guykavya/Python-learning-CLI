import torch
from torch.utils.data import WeightedRandomSampler

from solution import balanced_sampler, balanced_weights


def imbalanced(n_neg=900, n_pos=100):
    return torch.cat([torch.zeros(n_neg, dtype=torch.long), torch.ones(n_pos, dtype=torch.long)])


def test_weights_example():
    w = balanced_weights(torch.tensor([0, 0, 0, 1]))
    assert tuple(w.shape) == (4,), f"one weight per EXAMPLE, shape (4,), got {tuple(w.shape)}: index the per-class weights with y."
    assert torch.allclose(w, torch.tensor([1 / 3, 1 / 3, 1 / 3, 1.0])), (
        f"expected [1/3, 1/3, 1/3, 1], got {w.tolist()}: weight = 1 / (count of the example's class), from torch.bincount(y).")
    assert w.is_floating_point(), "weights must be floats: 1 / count in integers is 0."


def test_each_class_has_equal_total_weight():
    y = torch.tensor([2, 0, 2, 2, 1, 0, 2, 2, 2, 2])
    w = balanced_weights(y)
    totals = [w[y == c].sum().item() for c in range(3)]
    assert all(abs(t - 1.0) < 1e-6 for t in totals), f"each class's weights must add up to 1, got {totals}."
    assert w[0].item() == w[2].item(), "examples of the same class need the same weight."


def test_sampler_balances_binary():
    y = imbalanced()
    s = balanced_sampler(y, 2000, seed=0)
    assert isinstance(s, WeightedRandomSampler), "return a torch.utils.data.WeightedRandomSampler."
    idx = torch.tensor(list(s))
    assert len(idx) == 2000, f"num_samples=2000 draws, got {len(idx)}."
    share = y[idx].float().mean().item()
    assert abs(share - 0.5) < 0.05, (
        f"positive share in the draws is {share:.3f}, expected 0.5 +- 0.05 (the data have 10%): weights must be 1 / class count, "
        "and replacement=True.")
    assert len(set(idx.tolist())) < 2000, "with replacement some indices repeat: replacement=True."


def test_sampler_balances_three_classes_and_is_reproducible():
    y = torch.cat([torch.zeros(700, dtype=torch.long), torch.ones(250, dtype=torch.long), torch.full((50,), 2, dtype=torch.long)])
    idx = torch.tensor(list(balanced_sampler(y, 3000, seed=1)))
    shares = torch.bincount(y[idx], minlength=3).float() / 3000
    assert ((shares - 1 / 3).abs() < 0.05).all(), f"three classes should each get about 1/3 of the draws, got {shares.tolist()}."
    again = torch.tensor(list(balanced_sampler(y, 3000, seed=1)))
    assert torch.equal(idx, again), "the same seed must give the same draws: seed a torch.Generator and pass it to the sampler."
    other = torch.tensor(list(balanced_sampler(y, 3000, seed=2)))
    assert not torch.equal(idx, other), "different seeds should give different draws."
