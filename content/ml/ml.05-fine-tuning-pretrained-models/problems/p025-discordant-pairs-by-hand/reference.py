import numpy as np


def discordant(correct_a, correct_b):
    """(b, c, diff): b = A right & B wrong, c = A wrong & B right, diff = (b - c) / n. ValueError on bad lengths."""
    ca, cb = np.asarray(correct_a, dtype=bool), np.asarray(correct_b, dtype=bool)
    if ca.shape != cb.shape or ca.size == 0:
        raise ValueError("correct_a and correct_b must have the same, non-zero length")
    b, c = int((ca & ~cb).sum()), int((~ca & cb).sum())
    return b, c, (b - c) / ca.size
