import torch
import torch.nn.functional as F


def conv2d_naive(x, weight, bias, padding=0, stride=1):
    N, C_in, H, W = x.shape
    C_out, _, k, _ = weight.shape
    xp = F.pad(x, (padding,) * 4)
    H_out = (H + 2 * padding - k) // stride + 1
    W_out = (W + 2 * padding - k) // stride + 1
    out = torch.zeros(N, C_out, H_out, W_out, dtype=x.dtype)
    for n in range(N):
        for co in range(C_out):
            for i in range(H_out):
                for j in range(W_out):
                    window = xp[n, :, i * stride:i * stride + k, j * stride:j * stride + k]
                    out[n, co, i, j] = (window * weight[co]).sum() + bias[co]
    return out
