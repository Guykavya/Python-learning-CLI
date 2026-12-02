import torch
import torch.nn.functional as F
from torch import nn

from solution import predict_proba


def cnn():
    torch.manual_seed(0)
    m = nn.Sequential(nn.Conv2d(1, 4, 3, padding=1), nn.BatchNorm2d(4), nn.ReLU(), nn.Flatten(), nn.Dropout(0.5), nn.Linear(4 * 36, 5))
    m.train()                                          # as after training
    return m


def images(n=8, seed=1):
    return torch.randn(n, 1, 6, 6, generator=torch.Generator().manual_seed(seed))


def eval_probs(m, X):
    m.eval()
    with torch.no_grad():
        return F.softmax(m(X), dim=1)


def test_shape_rows_sum_to_one_no_grad():
    m, X = cnn(), images()
    for tta in (False, True):
        p = predict_proba(m, X, tta)
        assert tuple(p.shape) == (8, 5), f"(N, n_classes) = (8, 5) expected, got {tuple(p.shape)}. Softmax over dim=1 (the classes)."
        assert torch.allclose(p.sum(1), torch.ones(8), atol=1e-6), "every row must sum to 1."
        assert (p >= 0).all(), "probabilities cannot be negative."
        assert not p.requires_grad, "compute under torch.no_grad(): the result must not require grad."


def test_eval_mode_and_repeatable():
    m, X = cnn(), images()
    a, b = predict_proba(m, X), predict_proba(m, X)
    assert torch.equal(a, b), "two calls gave different probabilities: put the model in eval mode (dropout off)."
    assert torch.allclose(a, eval_probs(m, X), atol=1e-6), "without TTA the result must be softmax(model(X)) in eval mode."


def test_tta_averages_probabilities_of_original_and_flipped():
    m, X = cnn(), images(seed=2)
    keep = X.clone()
    got = predict_proba(m, X, tta=True)
    assert torch.equal(X, keep), "predict_proba must not modify X."
    want = (eval_probs(m, X) + eval_probs(m, X.flip(3))) / 2
    assert torch.allclose(got, want, atol=1e-6), (
        "with tta=True return the MEAN of the probabilities of X and X.flip(3) (left-right flip). Averaging logits first, or flipping "
        "another dimension, gives different numbers.")
    assert not torch.allclose(got, eval_probs(m, X), atol=1e-4), "TTA must change the result for a model that is not flip-invariant."


def test_flip_invariant_model_is_unchanged_by_tta():
    torch.manual_seed(3)
    pooled = nn.Sequential(nn.Conv2d(1, 3, 1), nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(3, 4))
    X = images(seed=4)
    assert torch.allclose(predict_proba(pooled, X), predict_proba(pooled, X, tta=True), atol=1e-6), (
        "a model that averages over all pixels does not notice a flip, so TTA must change nothing for it.")
