import numpy as np


def distance_contrast(d, n, seed):
    return 1.0


def contrast_table(dims, n, seed):
    return [(d, distance_contrast(d, n, seed)) for d in dims]
