import torch


class ClampSTE(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, lo, hi):
        # save x (and remember lo, hi on ctx) for the backward pass, then return the clamped values
        return x.clone()

    @staticmethod
    def backward(ctx, grad_out):
        # gradient passes where lo <= x <= hi, 0 elsewhere; one return value per input of forward
        return grad_out, None, None
