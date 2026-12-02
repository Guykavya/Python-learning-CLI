import torch
from torch import nn


def prune_neurons(model, keep):
    """Keep the `keep` hidden units of layer 1 with the largest incoming weight norm; shrink both affected matrices.

    model = Sequential(Linear, ReLU, Linear, ReLU, Linear). Return a NEW Sequential of the same shape of layers.
    """
    raise NotImplementedError
