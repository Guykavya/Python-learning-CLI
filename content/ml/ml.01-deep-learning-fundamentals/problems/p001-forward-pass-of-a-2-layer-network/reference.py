import numpy as np


def forward(X, params, act=np.tanh):
    A = np.asarray(X, dtype=float)
    for i, (W, b) in enumerate(params):
        Z = A @ W + b
        A = act(Z) if i < len(params) - 1 else Z
    return A
