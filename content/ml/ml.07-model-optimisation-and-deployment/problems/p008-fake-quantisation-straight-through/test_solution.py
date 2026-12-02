import torch
import torch.nn.functional as F
from torch import nn

from solution import QATLinear, RoundSTE


def expected_weight(w, bits):
    qmax = 2 ** (bits - 1) - 1
    scale = w.abs().amax(dim=1, keepdim=True) / qmax
    return torch.clamp(torch.round(w / scale), -qmax, qmax) * scale


def test_forward_rounds():
    x = torch.tensor([0.4, 1.6, -2.4, 3.2, -0.6])
    assert RoundSTE.apply(x).tolist() == [0.0, 2.0, -2.0, 3.0, -1.0], "The forward pass is torch.round: nearest integer."


def test_backward_passes_the_gradient_through_unchanged():
    x = torch.tensor([0.4, 1.6, -2.4, 3.2], requires_grad=True)
    RoundSTE.apply(x).sum().backward()
    assert x.grad is not None, "No gradient reached x: RoundSTE must define backward (the gradient of plain round() is zero)."
    assert x.grad.tolist() == [1.0, 1.0, 1.0, 1.0], "Straight-through estimator: backward returns grad_out unchanged, so d sum / d x = 1 everywhere."


def test_backward_scales_with_the_upstream_gradient():
    x = torch.tensor([0.3, 0.7], requires_grad=True)
    (RoundSTE.apply(x) * torch.tensor([2.0, -3.0])).sum().backward()
    assert x.grad.tolist() == [2.0, -3.0], "backward must return the upstream gradient grad_out, not a constant 1."


def test_forward_equals_a_matmul_with_the_fake_quantised_weight():
    lin = nn.Linear(6, 4)
    x = torch.randn(5, 6)
    qat = QATLinear(lin, bits=4)
    want = F.linear(x, expected_weight(lin.weight.detach(), 4), lin.bias.detach())
    assert torch.allclose(qat(x), want, atol=1e-6), "QATLinear forward = F.linear(x, fake-quantised weight, bias). Scale per output row: weight.abs().amax(dim=1, keepdim=True) / qmax; the bias stays float."


def test_the_stored_weight_stays_float_and_unchanged():
    lin = nn.Linear(6, 4)
    before = lin.weight.detach().clone()
    qat = QATLinear(lin, bits=3)
    qat(torch.randn(2, 6))
    assert torch.equal(lin.weight.detach(), before), "Fake quantisation is only for the forward pass; the stored float32 weight must not be overwritten."


def test_the_weight_receives_a_gradient_through_the_rounding():
    lin = nn.Linear(6, 4)
    qat = QATLinear(lin, bits=2)
    qat(torch.randn(8, 6)).pow(2).sum().backward()
    assert lin.weight.grad is not None and lin.weight.grad.abs().sum() > 0, "The weight got no gradient. Use RoundSTE.apply, not torch.round, inside the forward pass."


def test_fake_quantised_weights_lie_on_the_grid():
    lin = nn.Linear(5, 3)
    qat = QATLinear(lin, bits=3)
    x = torch.eye(5)                                  # identity input: the output rows are the weight columns plus the bias
    w_eff = (qat(x) - lin.bias.detach()).T            # shape (3, 5)
    qmax = 3
    scale = lin.weight.detach().abs().amax(dim=1, keepdim=True) / qmax
    ints = w_eff / scale
    assert torch.allclose(ints, ints.round(), atol=1e-4), "Every effective weight must be an integer multiple of its row's scale."
    assert ints.abs().max() <= qmax + 1e-4, "With 3 bits the integers lie in [-3, 3]; clamp after rounding."
