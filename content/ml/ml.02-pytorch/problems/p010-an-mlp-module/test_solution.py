import torch
from torch import nn

from solution import MLP


def n_params(m):
    return sum(p.numel() for p in m.parameters())


def test_parameter_count_and_registration():
    m = MLP([64, 32, 16, 10])
    assert isinstance(m, nn.Module), "MLP must subclass nn.Module."
    assert n_params(m) > 0, (
        "parameters() is empty: layers kept in a plain Python list are NOT registered. Use nn.Sequential(*layers) or nn.ModuleList.")
    assert n_params(m) == 2778, f"[64, 32, 16, 10] has 64*32+32 + 32*16+16 + 16*10+10 = 2778 parameters, got {n_params(m)}."
    linears = [l for l in m.modules() if isinstance(l, nn.Linear)]
    assert len(linears) == 3, f"expected 3 Linear layers for 4 sizes, found {len(linears)}."
    assert len(m.state_dict()) == 6, f"state_dict should hold 6 tensors (3 weights, 3 biases), got {len(m.state_dict())}."


def test_output_shape_and_no_final_activation():
    torch.manual_seed(1)
    m = MLP([5, 7, 3])
    out = m(torch.randn(40, 5))
    assert tuple(out.shape) == (40, 3), f"output shape should be (N, sizes[-1]) = (40, 3), got {tuple(out.shape)}."
    assert (out < 0).any(), "no output is negative: the LAST layer must output raw logits, without ReLU."


def test_relu_between_layers():
    m = MLP([3, 4, 4, 2])
    relus = [l for l in m.modules() if isinstance(l, nn.ReLU)]
    assert len(relus) == 2, f"a [3, 4, 4, 2] MLP has 2 hidden layers, so 2 ReLUs; found {len(relus)}."
    one = MLP([3, 2])
    assert not any(isinstance(l, nn.ReLU) for l in one.modules()), "a single-layer MLP is just Linear: no ReLU."
    with torch.no_grad():
        lin = [l for l in m.modules() if isinstance(l, nn.Linear)]
        for l in lin:
            l.weight.fill_(-1.0); l.bias.fill_(0.0)
        lin[-1].weight.fill_(1.0); lin[-1].bias.fill_(0.5)
    out = m(torch.ones(1, 3))
    assert torch.allclose(out, torch.tensor([[0.5, 0.5]])), (
        f"with negative hidden pre-activations ReLU gives 0, so the output is the last bias 0.5; got {out.tolist()}: "
        "apply ReLU after every hidden Linear.")


def test_dropout_only_when_asked():
    count = lambda m: sum(isinstance(l, nn.Dropout) for l in m.modules())
    assert count(MLP([4, 8, 8, 2])) == 0, "dropout=0 (the default) must add no Dropout layers."
    assert count(MLP([4, 8, 8, 2], dropout=0.3)) == 2, "dropout > 0 adds one Dropout after each hidden ReLU (2 here), none after the last layer."
    m = MLP([4, 8, 2], dropout=0.5)
    x = torch.randn(16, 4)
    m.eval()
    assert torch.equal(m(x), m(x)), "in eval mode two forward passes must be equal: Dropout must be a registered submodule so eval() reaches it."
    m.train()
    torch.manual_seed(0)
    assert not torch.equal(m(x), m(x)), "in train mode dropout makes two forward passes differ."
