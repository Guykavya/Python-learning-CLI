import torch


def conv2d_naive(img, kernel):
    H, W = img.shape
    kh, kw = kernel.shape
    out = torch.empty(H - kh + 1, W - kw + 1, dtype=img.dtype)
    for i in range(H - kh + 1):
        for j in range(W - kw + 1):
            out[i, j] = (img[i:i + kh, j:j + kw] * kernel).sum()
    return out
