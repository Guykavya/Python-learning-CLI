import math

import pytest
import torch
import torch.nn.functional as F

from solution import loss_for


def test_multiclass_matches_formula_and_int32_target():
    logits = torch.tensor([[2.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    loss = loss_for("multiclass", logits, torch.tensor([0, 2], dtype=torch.int32))
    p0 = math.exp(2) / (math.exp(2) + 2)
    want = (-math.log(p0) + math.log(3)) / 2
    assert abs(loss.item() - want) < 1e-5, (
        f"multiclass loss should be the mean cross-entropy {want:.4f}, got {loss.item():.4f}: F.cross_entropy on RAW logits "
        "(no softmax first) with the target converted to long.")
    torch.manual_seed(0)
    big = torch.randn(6, 4)
    y = torch.tensor([0, 3, 1, 2, 2, 0])
    manual = -F.log_softmax(big, 1)[torch.arange(6), y].mean()
    assert torch.allclose(loss_for("multiclass", big, y), manual, atol=1e-6), "multiclass loss differs from -log_softmax[true class].mean()."


def test_binary_with_int_and_bool_targets():
    loss = loss_for("binary", torch.zeros(4), torch.tensor([1, 0, 1, 0]))
    assert abs(loss.item() - math.log(2)) < 1e-6, (
        f"logits 0 mean probability 0.5, so the loss is ln 2 = 0.6931, got {loss.item():.4f}: use BCE WITH LOGITS and a float target.")
    logits = torch.tensor([[1.0], [-2.0], [0.5]])
    target = torch.tensor([[True], [False], [True]])
    want = F.binary_cross_entropy_with_logits(logits, target.float())
    assert torch.allclose(loss_for("binary", logits, target), want), "a bool (N, 1) target of the same shape must work: convert it to float."


def test_regression_value():
    pred = torch.tensor([1.0, 2.0, 4.0])
    loss = loss_for("regression", pred, torch.tensor([1, 1, 1]))
    assert abs(loss.item() - (0 + 1 + 9) / 3) < 1e-6, f"MSE of [1,2,4] against [1,1,1] is 10/3, got {loss.item()}."


@pytest.mark.parametrize("task", ["binary", "regression"])
def test_shape_mismatch_raises_instead_of_broadcasting(task):
    with pytest.raises(ValueError) as info:
        loss_for(task, torch.zeros(5, 1), torch.zeros(5))
    msg = str(info.value)
    assert "(5, 1)" in msg and "(5,)" in msg, (
        f"the error message should name both shapes (5, 1) and (5,), got: {msg!r}. A clear message saves the learner the debugging.")
    with pytest.raises(ValueError):
        loss_for(task, torch.zeros(5), torch.zeros(5, 1))


def test_multiclass_refuses_bad_targets():
    logits = torch.randn(4, 3)
    with pytest.raises(ValueError):
        loss_for("multiclass", logits, torch.tensor([0.0, 1.0, 2.0, 1.0]))
    with pytest.raises(ValueError):
        loss_for("multiclass", logits, torch.tensor([[0], [1], [2], [1]]))
    with pytest.raises(ValueError):
        loss_for("multiclass", logits, torch.tensor([0, 1, 2]))
    with pytest.raises(ValueError):
        loss_for("multiclass", torch.randn(4), torch.tensor([0, 1, 0, 1]))


def test_unknown_task_and_graph_kept():
    with pytest.raises(ValueError):
        loss_for("ranking", torch.zeros(2), torch.zeros(2))
    logits = torch.randn(3, 2, requires_grad=True)
    loss_for("multiclass", logits, torch.tensor([0, 1, 1])).backward()
    assert logits.grad is not None, "the returned loss must keep the graph: do not call .item() or .detach() on it."
