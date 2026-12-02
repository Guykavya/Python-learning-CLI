import torch
import torch.nn.functional as F


def conv2d_naive(x, weight, bias, padding=0, stride=1):
    """x (N, C_in, H, W), weight (C_out, C_in, k, k), bias (C_out,) -> (N, C_out, H_out, W_out). Plain loops."""
    N, C_in, H, W = x.shape
    C_out, _, k, _ = weight.shape
    return torch.zeros(N, C_out, 1, 1, dtype=x.dtype)        # TODO: pad, then one weighted window sum per output value
