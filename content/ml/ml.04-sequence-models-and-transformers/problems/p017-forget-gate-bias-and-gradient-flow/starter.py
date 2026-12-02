import torch
from torch import nn


def set_forget_bias(lstm, value):
    """Set the forget-gate slice of layer 0's biases: bias_ih_l0[H:2H] = value, bias_hh_l0[H:2H] = 0."""
    pass                                                               # TODO


def grad_ratio(cell, seed=0, forget_bias=None, T=80, D=8, H=32, B=16):
    """|gradient at input step 0| / |gradient at input step T-1| for a loss on the last output only."""
    return 1.0                                                         # TODO
