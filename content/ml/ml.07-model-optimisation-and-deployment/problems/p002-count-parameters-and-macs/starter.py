from torch import nn


def count_params(model):
    """Number of parameters (weights and biases)."""
    raise NotImplementedError


def count_macs(model, input_shape):
    """Multiply-accumulates for ONE example. input_shape has no batch dimension: (n,) or (channels, height, width)."""
    raise NotImplementedError
