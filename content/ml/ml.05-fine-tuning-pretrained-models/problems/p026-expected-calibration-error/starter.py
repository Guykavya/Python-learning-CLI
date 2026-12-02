import numpy as np


def ece_table(conf, correct, bins=5):
    """(rows, ece): rows = [(lo, hi, n, mean_conf, accuracy)] for non-empty bins; bins [lo, hi), the last one closed at 1.0."""
    return [], 0.0
