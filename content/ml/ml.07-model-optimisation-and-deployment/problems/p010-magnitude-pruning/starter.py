import numpy as np


def prune_by_magnitude(weights, fraction):
    """Copy of `weights` with the smallest `fraction` (by absolute value) set to zero. k = int(size * fraction)."""
    raise NotImplementedError


def sparsity(weights):
    """Fraction of entries that are exactly zero."""
    raise NotImplementedError
