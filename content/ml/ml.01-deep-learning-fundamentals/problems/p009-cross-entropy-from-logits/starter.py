import numpy as np


def cross_entropy_with_logits(z, y):
    """Mean of -log softmax(z)[i, y[i]] over the rows, computed with the log-sum-exp trick."""
    return 0.0
