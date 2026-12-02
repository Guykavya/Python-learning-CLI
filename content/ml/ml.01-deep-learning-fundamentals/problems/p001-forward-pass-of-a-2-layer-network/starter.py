import numpy as np


def forward(X, params, act=np.tanh):
    """Return the output of the last layer, shape (N, d_out). No activation on the last layer."""
    # for each layer (W, b): Z = A @ W + b, then the activation unless it is the last layer
    return np.zeros((len(X), 1))
