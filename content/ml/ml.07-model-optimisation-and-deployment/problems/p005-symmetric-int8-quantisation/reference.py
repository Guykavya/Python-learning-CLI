import numpy as np


def quantise_symmetric(values, bits=8):
    """Map floats to integers in [-qmax, qmax] with ONE scale. Returns (int8 array, scale)."""
    values = np.asarray(values)
    qmax = 2 ** (bits - 1) - 1
    peak = float(np.abs(values).max()) if values.size else 0.0
    scale = peak / qmax if peak > 0 else 1.0
    q = np.clip(np.round(values / scale), -qmax, qmax).astype(np.int8)
    return q, scale


def dequantise(q, scale):
    """Integers back to float32."""
    return q.astype(np.float32) * np.float32(scale)
