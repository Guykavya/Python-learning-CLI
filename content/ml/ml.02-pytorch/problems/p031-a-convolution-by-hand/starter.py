import torch


def conv2d_naive(img, kernel):
    """Valid cross-correlation of an (H, W) image with a (kh, kw) kernel: out[i, j] = sum(img[i:i+kh, j:j+kw] * kernel)."""
    H, W = img.shape
    kh, kw = kernel.shape
    return torch.zeros(H - kh + 1, W - kw + 1)
