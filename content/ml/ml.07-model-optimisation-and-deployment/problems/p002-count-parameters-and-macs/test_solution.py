import torch
from torch import nn

from solution import count_macs, count_params


def mlp(*sizes):
    layers = []
    for a, b in zip(sizes, sizes[1:]):
        layers += [nn.Linear(a, b), nn.ReLU()]
    return nn.Sequential(*layers[:-1])


def test_params_of_an_mlp_include_the_biases():
    m = mlp(64, 1024, 10)
    assert count_params(m) == 64 * 1024 + 1024 + 1024 * 10 + 10, "Parameters = weights + biases: 76,810 for 64 -> 1024 -> 10. Count the bias vectors too."
    assert count_params(mlp(3, 2)) == 8, "Linear(3, 2) has 6 weights and 2 biases = 8 parameters."


def test_macs_of_an_mlp_do_not_include_the_biases():
    m = mlp(64, 1024, 10)
    assert count_macs(m, (64,)) == 64 * 1024 + 1024 * 10, "MACs of a Linear layer are in * out per example (75,776 here). Biases are not multiply-accumulates."
    assert count_macs(mlp(3, 2), (3,)) == 6, "Linear(3, 2) does 3 * 2 = 6 MACs."


def test_activations_and_flatten_cost_nothing():
    m = nn.Sequential(nn.Flatten(), nn.Linear(16, 4), nn.ReLU())
    assert count_macs(m, (1, 4, 4)) == 64, "Flatten and ReLU have no MACs; only Linear(16, 4) counts: 16 * 4 = 64."


def test_conv_macs_follow_the_output_size():
    m = nn.Sequential(nn.Conv2d(1, 8, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
                      nn.Conv2d(8, 16, 3), nn.ReLU(), nn.Flatten(), nn.Linear(64, 10))
    # conv1: 8x8 output, 8 channels, 1 input channel, 3x3 -> 8*8*8*1*9 = 4608
    # pool: 8x4x4;  conv2: 2x2 output, 16 channels, 8 input channels, 3x3 -> 2*2*16*8*9 = 4608;  linear 64*10 = 640
    assert count_macs(m, (1, 8, 8)) == 4608 + 4608 + 640, "Conv MACs = out_h * out_w * out_channels * in_channels * kh * kw. Track the shape through padding, pooling and the second conv."
    assert count_params(m) == (8 * 9 + 8) + (16 * 8 * 9 + 16) + (64 * 10 + 10), "Conv parameters = out * in * kh * kw weights + out biases."


def test_stride_changes_the_output_size():
    m = nn.Sequential(nn.Conv2d(3, 4, 3, stride=2))
    assert count_macs(m, (3, 9, 9)) == 4 * 4 * 4 * 3 * 9, "With stride 2 and no padding a 9x9 input gives a 4x4 output: (9 - 3) // 2 + 1."


def test_the_model_is_not_run_or_changed():
    m = mlp(5, 3, 2)
    before = [p.clone() for p in m.parameters()]
    count_macs(m, (5,))
    assert all(torch.equal(a, b) for a, b in zip(before, m.parameters())), "Counting must not touch the weights."
