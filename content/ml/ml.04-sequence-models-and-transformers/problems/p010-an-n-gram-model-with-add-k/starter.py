import math
from collections import Counter


def ngram_val_loss(train, val, n, k, V):
    """Average cross-entropy (natural log) on val of an add-k smoothed n-gram model counted on train."""
    return math.log(V)                                                  # TODO: count on train, score val
