import torch
from torch import nn

from solution import LoRALinear


def make(d_in=6, d_out=4, r=2, alpha=4, bias=True, seed=0):
    torch.manual_seed(seed)
    base = nn.Linear(d_in, d_out, bias=bias)
    return base, LoRALinear(base, r=r, alpha=alpha)


def test_starts_equal_to_base():
    base, lora = make()
    x = torch.randn(5, 6)
    assert torch.equal(lora(x), base(x)), "at initialisation B = 0, so the output must equal the base layer's exactly."


def test_shapes_scale_and_trainable_parameters():
    base, lora = make(d_in=6, d_out=4, r=2, alpha=4)
    assert tuple(lora.A.shape) == (2, 6) and tuple(lora.B.shape) == (4, 2), "A is (r, d_in) and B is (d_out, r)."
    assert lora.scale == 2.0 and lora.r == 2, "scale = alpha / r = 4 / 2."
    assert torch.count_nonzero(lora.B) == 0 and torch.count_nonzero(lora.A) > 0, "B starts at zero, A random."
    assert not any(p.requires_grad for p in base.parameters()), "the base layer's weight and bias must be frozen."
    n = sum(p.numel() for p in lora.parameters() if p.requires_grad)
    assert n == 2 * (6 + 4), f"{n} trainable parameters; only A and B train: r * (d_in + d_out) = 20."


def test_forward_formula():
    base, lora = make()
    with torch.no_grad():
        lora.B.normal_(0, 0.5)
    x = torch.randn(3, 6)
    want = base(x) + lora.scale * (x @ lora.A.T @ lora.B.T)
    assert torch.allclose(lora(x), want, atol=1e-6), "forward = base(x) + scale * x A^T B^T."


def test_gradients_at_start():
    base, lora = make()
    lora(torch.randn(5, 6)).pow(2).sum().backward()
    assert base.weight.grad is None, "the frozen base weight must not receive a gradient."
    assert lora.A.grad is not None and torch.count_nonzero(lora.A.grad) == 0, "A's gradient passes through B = 0, so it is exactly 0."
    assert lora.B.grad is not None and lora.B.grad.abs().max() > 0, "B must receive a non-zero gradient at the first step."


def test_merged_gives_same_outputs_and_is_independent():
    for bias in (True, False):
        base, lora = make(d_in=8, d_out=5, r=3, alpha=6, bias=bias, seed=1)
        with torch.no_grad():
            lora.B.normal_(0, 0.5)
        x = torch.randn(7, 8)
        m = lora.merged()
        assert type(m) is nn.Linear, "merged() returns a plain nn.Linear."
        assert (m.bias is None) == (not bias), "the merged layer has a bias exactly when the base has one."
        assert torch.allclose(m(x), lora(x), atol=1e-5), f"merged (bias={bias}) must give the same outputs: weight = W + scale * B @ A."
        before = lora(x).detach().clone()
        with torch.no_grad():
            m.weight.zero_()
        assert torch.allclose(lora(x), before), "merged() must return a NEW layer; changing it must not change the LoRA layer."


def test_dropout_only_in_training():
    torch.manual_seed(0)
    base = nn.Linear(6, 4)
    lora = LoRALinear(base, r=2, alpha=4, dropout=0.5)
    with torch.no_grad():
        lora.B.normal_(0, 0.5)
    lora.eval()
    x = torch.randn(3, 6)
    assert torch.allclose(lora(x), lora(x)), "in eval mode dropout is off, so outputs are repeatable."
