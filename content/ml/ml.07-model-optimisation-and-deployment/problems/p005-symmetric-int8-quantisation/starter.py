import numpy as np


def quantise_symmetric(values, bits=8):
    """Map floats to integers in [-qmax, qmax] with ONE scale. Returns (int8 array, scale)."""
    raise NotImplementedError


def dequantise(q, scale):
    """Integers back to float32."""
    raise NotImplementedError
