import numpy as np
import torch
import torch.nn.functional as F

from solution import mixup, soft_cross_entropy


def data(n=12, seed=0):
    g = torch.Generator().manual_seed(seed)
    return torch.randn(n, 1, 4, 4, generator=g, dtype=torch.float64), torch.randint(0, 5, (n,), generator=g)


def test_shapes_types_and_rows_sum_to_one():
    x, y = data()
    x_mix, y_soft, lam, perm = mixup(x, y, 5, 0.4, np.random.default_rng(0))
    assert tuple(x_mix.shape) == tuple(x.shape), f"x_mix must have the shape of x {tuple(x.shape)}, got {tuple(x_mix.shape)}."
    assert tuple(y_soft.shape) == (12, 5), f"y_soft must be (N, n_classes) = (12, 5), got {tuple(y_soft.shape)}."
    assert type(lam) is float and 0.0 <= lam <= 1.0, f"lam must be a Python float in [0, 1], got {lam!r} ({type(lam).__name__})."
    assert perm.dtype == torch.long and sorted(perm.tolist()) == list(range(12)), "perm must be a torch.long permutation of 0..N-1."
    assert torch.allclose(y_soft.sum(1).double(), torch.ones(12, dtype=torch.float64)), "each row of y_soft must sum to 1."
    assert 0.0 < lam < 1.0 and not torch.equal(perm, torch.arange(12)), "with this seed lam should be strictly between 0 and 1 and the pairing shuffled."


def test_mixing_formula():
    x, y = data(seed=1)
    keep = (x.clone(), y.clone())
    x_mix, y_soft, lam, perm = mixup(x, y, 5, 1.0, np.random.default_rng(3))
    assert torch.equal(x, keep[0]) and torch.equal(y, keep[1]), "mixup must not modify x or y."
    assert torch.allclose(x_mix, lam * x + (1 - lam) * x[perm], atol=1e-12), "x_mix must be lam * x + (1 - lam) * x[perm] with ONE lam for the batch."
    oh = F.one_hot(y, 5).double()
    assert torch.allclose(y_soft.double(), lam * oh + (1 - lam) * oh[perm], atol=1e-6), (
        "y_soft must be lam * onehot(y) + (1 - lam) * onehot(y[perm]): mix one-hot rows, not integer labels.")


def test_reproducible_for_the_same_seed():
    x, y = data(seed=2)
    a = mixup(x, y, 5, 0.4, np.random.default_rng(7))
    b = mixup(x, y, 5, 0.4, np.random.default_rng(7))
    assert a[2] == b[2] and torch.equal(a[3], b[3]) and torch.equal(a[0], b[0]), "the same rng seed must give the same lam, perm and x_mix: draw only from rng."


def test_alpha_shapes_the_distribution_of_lambda():
    x, y = data(4, seed=3)
    rng = np.random.default_rng(11)
    small = [mixup(x, y, 5, 0.2, rng)[2] for _ in range(300)]
    big = [mixup(x, y, 5, 20.0, rng)[2] for _ in range(300)]
    d_small = float(np.mean(np.abs(np.array(small) - 0.5)))
    d_big = float(np.mean(np.abs(np.array(big) - 0.5)))
    assert d_small > 0.3, f"with alpha=0.2, Beta(alpha, alpha) puts lam near 0 or 1: mean |lam - 0.5| should be > 0.3, got {d_small:.3f}."
    assert d_big < 0.1, f"with alpha=20 lam stays near 0.5: mean |lam - 0.5| should be < 0.1, got {d_big:.3f}. Use rng.beta(alpha, alpha)."


def test_soft_cross_entropy_values():
    z = torch.zeros(1, 4)
    got = soft_cross_entropy(z, torch.tensor([[0.5, 0.5, 0.0, 0.0]]))
    assert got.dim() == 0, "soft_cross_entropy must return a 0-d tensor (the mean over the batch)."
    assert abs(got.item() - np.log(4)) < 1e-6, f"uniform logits over 4 classes give ln 4 = 1.3863 for any targets, got {got.item():.4f}."
    g = torch.Generator().manual_seed(5)
    logits = torch.randn(10, 6, generator=g, dtype=torch.float64) * 3
    y = torch.randint(0, 6, (10,), generator=g)
    hard = soft_cross_entropy(logits, F.one_hot(y, 6).double())
    assert torch.allclose(hard, F.cross_entropy(logits, y)), "with one-hot targets the soft loss must equal F.cross_entropy (mean over the batch)."
    big = soft_cross_entropy(torch.tensor([[1000.0, 0.0]]), torch.tensor([[0.0, 1.0]]))
    assert torch.isfinite(big) and abs(big.item() - 1000.0) < 1e-3, "use F.log_softmax: log(softmax(z)) gives inf for large logits."


def test_mixup_loss_identity():
    x, y = data(16, seed=4)
    x_mix, y_soft, lam, perm = mixup(x, y, 5, 0.4, np.random.default_rng(2))
    torch.manual_seed(0)
    model = torch.nn.Sequential(torch.nn.Flatten(), torch.nn.Linear(16, 5)).double()
    out = model(x_mix)
    left = soft_cross_entropy(out, y_soft.double()).double()
    right = lam * F.cross_entropy(out, y) + (1 - lam) * F.cross_entropy(out, y[perm])
    assert torch.allclose(left, right, atol=1e-10), (
        f"the soft-target loss ({left.item():.6f}) must equal lam*CE(out, y) + (1-lam)*CE(out, y[perm]) ({right.item():.6f}).")
