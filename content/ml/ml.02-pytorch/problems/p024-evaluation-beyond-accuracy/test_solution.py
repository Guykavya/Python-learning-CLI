import torch

from solution import confusion, precision, recall


def loop_confusion(pred, y, n):
    cm = [[0] * n for _ in range(n)]
    for p, t in zip(pred.tolist(), y.tolist()):
        cm[t][p] += 1
    return cm


def test_example():
    y = torch.tensor([0, 0, 1, 1, 1, 2])
    pred = torch.tensor([0, 1, 1, 1, 0, 1])
    cm = confusion(pred, y, 4)
    assert tuple(cm.shape) == (4, 4), f"cm must be (n, n) = (4, 4) even if class 3 never appears, got {tuple(cm.shape)}: use minlength."
    assert cm.tolist() == [[1, 1, 0, 0], [1, 2, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]], (
        f"got {cm.tolist()}: rows are TRUE classes, columns PREDICTED classes (cm[true, pred]). Did you swap them?")
    r = recall(cm)
    assert not torch.isnan(r).any(), f"recall has nan {r.tolist()}: class 3 has no true examples, so its recall must be 0, not 0/0."
    assert torch.allclose(r.double(), torch.tensor([0.5, 2 / 3, 0.0, 0.0], dtype=torch.float64), atol=1e-6), (
        f"recall should be [0.5, 0.667, 0, 0] (diag / ROW sums), got {r.tolist()}.")
    p = precision(cm)
    assert not torch.isnan(p).any(), f"precision has nan {p.tolist()}: a class never predicted gets precision 0."
    assert torch.allclose(p.double(), torch.tensor([0.5, 0.5, 0.0, 0.0], dtype=torch.float64), atol=1e-6), (
        f"precision should be [0.5, 0.5, 0, 0] (diag / COLUMN sums), got {p.tolist()}.")


def test_matches_python_loop_on_random_data():
    g = torch.Generator().manual_seed(0)
    y = torch.randint(0, 7, (500,), generator=g)
    pred = torch.where(torch.rand(500, generator=g) < 0.7, y, torch.randint(0, 7, (500,), generator=g))
    cm = confusion(pred, y, 7)
    assert cm.tolist() == loop_confusion(pred, y, 7), "confusion differs from a plain double count on 500 random examples."
    assert cm.sum().item() == 500, "the entries of cm must add up to the number of examples."
    assert torch.equal(cm.sum(1), torch.bincount(y, minlength=7)), "row i must add up to the number of TRUE examples of class i."
    acc = (pred == y).sum().item() / 500
    assert abs(cm.diag().sum().item() / 500 - acc) < 1e-9, "the diagonal holds the correct predictions: its sum / N is the accuracy."


def test_perfect_and_float_dtype():
    y = torch.tensor([0, 1, 2, 2])
    cm = confusion(y, y, 3)
    assert cm.dtype == torch.long, f"counts should be a long tensor, got {cm.dtype}."
    assert torch.equal(cm, torch.diag(torch.tensor([1, 1, 2]))), "perfect predictions give a diagonal matrix."
    assert recall(cm).is_floating_point() and precision(cm).is_floating_point(), "recall and precision must be float tensors (integer division gives 0)."
    assert recall(cm).tolist() == [1.0, 1.0, 1.0] and precision(cm).tolist() == [1.0, 1.0, 1.0], "perfect predictions give recall and precision 1."
