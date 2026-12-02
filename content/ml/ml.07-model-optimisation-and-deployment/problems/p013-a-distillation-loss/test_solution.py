import math

import torch
import torch.nn.functional as F

from solution import kd_loss


def test_alpha_zero_is_plain_cross_entropy():
    s, t = torch.randn(6, 5), torch.randn(6, 5)
    y = torch.tensor([0, 1, 2, 3, 4, 0])
    got = kd_loss(s, t, y, T=4.0, alpha=0.0)
    assert torch.allclose(got, F.cross_entropy(s, y), atol=1e-6), "With alpha = 0 only the hard-label term is left: plain cross-entropy of the student's logits (not divided by T)."


def test_the_hand_computed_soft_term():
    # teacher logits [2 ln 3, 0] at T = 2 -> softmax([ln 3, 0]) = [0.75, 0.25]; student logits [0, 0] -> [0.5, 0.5]
    # KL = 0.75 ln(0.75/0.5) + 0.25 ln(0.25/0.5) = 0.130812;  times T^2 = 4 -> 0.523248
    s = torch.zeros(1, 2)
    t = torch.tensor([[2 * math.log(3), 0.0]])
    got = kd_loss(s, t, torch.tensor([0]), T=2.0, alpha=1.0)
    assert abs(got.item() - 0.523248) < 1e-4, f"Expected 0.5232 = T^2 * KL = 4 * 0.1308; got {got.item():.4f}. Did you forget the T*T factor, divide only one side by T, or swap teacher and student in the KL?"


def test_identical_student_and_teacher_have_no_soft_loss():
    z = torch.randn(4, 3)
    got = kd_loss(z, z.clone(), torch.tensor([0, 1, 2, 0]), T=3.0, alpha=1.0)
    assert abs(got.item()) < 1e-6, "If the student already matches the teacher, the soft term is 0."


def test_the_mix_is_linear_in_alpha():
    s, t = torch.randn(5, 4), torch.randn(5, 4)
    y = torch.tensor([0, 1, 2, 3, 0])
    a0 = kd_loss(s, t, y, T=2.0, alpha=0.0)
    a1 = kd_loss(s, t, y, T=2.0, alpha=1.0)
    mid = kd_loss(s, t, y, T=2.0, alpha=0.25)
    assert torch.allclose(mid, 0.75 * a0 + 0.25 * a1, atol=1e-6), "loss = alpha * soft + (1 - alpha) * hard."


def test_gradcheck_in_float64():
    s = torch.randn(4, 3, dtype=torch.float64, requires_grad=True)
    t = torch.randn(4, 3, dtype=torch.float64)
    y = torch.tensor([0, 2, 1, 1])
    assert torch.autograd.gradcheck(lambda z: kd_loss(z, t, y, 2.0, 0.6), (s,)), "The analytic gradient does not match finite differences. Use log_softmax of the student and softmax of the teacher in F.kl_div."


def test_no_gradient_reaches_the_teacher():
    s = torch.randn(4, 3, requires_grad=True)
    t = torch.randn(4, 3, requires_grad=True)
    kd_loss(s, t, torch.tensor([0, 1, 2, 0]), 3.0, 0.7).backward()
    assert s.grad is not None and torch.isfinite(s.grad).all(), "The student must get a finite gradient."
    assert t.grad is None, "The teacher is fixed: detach its logits so that no gradient flows back into it."
