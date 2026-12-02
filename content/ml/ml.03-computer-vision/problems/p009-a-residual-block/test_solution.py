import torch
import torch.nn.functional as F
from torch import nn

from solution import ResBlock


def n_params(m):
    return sum(p.numel() for p in m.parameters())


def zero_convs(block):
    with torch.no_grad():
        for m in block.f.modules():
            if isinstance(m, nn.Conv2d):
                m.weight.zero_()


def test_output_shapes():
    x = torch.randn(4, 16, 8, 8)
    for args, want in [((16, 16), (4, 16, 8, 8)), ((16, 32, 2), (4, 32, 4, 4)), ((16, 8, 1), (4, 8, 8, 8)), ((16, 16, 2), (4, 16, 4, 4))]:
        got = tuple(ResBlock(*args)(x).shape)
        assert got == want, f"ResBlock{args} on (4, 16, 8, 8) must give {want}, got {got}."


def test_shortcut_is_identity_only_when_the_shape_stays():
    assert isinstance(ResBlock(16, 16).shortcut, nn.Identity), "with stride 1 and c_in == c_out the shortcut must be nn.Identity()."
    for args in [(16, 32, 1), (16, 16, 2), (8, 32, 2)]:
        sc = ResBlock(*args).shortcut
        convs = [m for m in sc.modules() if isinstance(m, nn.Conv2d)]
        assert convs, f"ResBlock{args} changes the shape, so the shortcut needs a 1x1 Conv2d projection."
        c = convs[0]
        assert c.kernel_size == (1, 1) and c.stride == (args[2], args[2]), (
            f"ResBlock{args}: the projection must be a 1x1 conv with stride {args[2]}, got kernel {c.kernel_size}, stride {c.stride}.")


def test_parameter_counts_match_the_layout():
    for args, want in [((16, 16), 4672), ((16, 32, 2), 14528), ((8, 16, 1), 3680)]:
        got = n_params(ResBlock(*args))
        assert got == want, (
            f"ResBlock{args} should have {want} parameters with the chapter's layout (3x3 convs without bias, BatchNorm2d after each "
            f"conv, a 1x1 conv + BatchNorm2d projection when the shape changes), got {got}.")


def test_zero_branch_gives_relu_of_the_input():
    torch.manual_seed(1)
    x = torch.randn(3, 16, 6, 6)
    blk = ResBlock(16, 16)
    zero_convs(blk)
    for mode in ("train", "eval"):
        getattr(blk, mode)()
        with torch.no_grad():
            out = blk(x)
        assert torch.allclose(out, F.relu(x), atol=1e-6), (
            f"({mode} mode) with every conv weight in f set to 0, F(x) = 0, so the block must return relu(x). "
            "Did you add the shortcut, and put the ReLU after the addition?")


def test_zero_branch_down_block_gives_relu_of_the_projection():
    torch.manual_seed(2)
    x = torch.randn(3, 16, 6, 6)
    blk = ResBlock(16, 32, stride=2).eval()
    zero_convs(blk)
    with torch.no_grad():
        out, want = blk(x), F.relu(blk.shortcut(x))
    assert torch.allclose(out, want, atol=1e-6), "with F(x) = 0 a down-sampling block must return relu(shortcut(x))."


def test_gradient_reaches_the_input_through_the_skip():
    blk = ResBlock(16, 16).eval()
    zero_convs(blk)
    x = (torch.rand(2, 16, 4, 4) + 0.5).requires_grad_()            # positive, so the final ReLU passes everything
    blk(x).sum().backward()
    assert torch.allclose(x.grad, torch.ones_like(x)), (
        "even with F(x) = 0 the gradient of sum(block(x)) w.r.t. x must be 1 everywhere: it flows through the identity path.")
