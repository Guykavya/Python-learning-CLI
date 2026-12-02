import math
from collections import Counter


def ngram_val_loss(train, val, n, k, V):
    """Average cross-entropy (natural log) on val of an add-k smoothed n-gram model counted on train."""
    train, val = [int(t) for t in train], [int(t) for t in val]
    c = n - 1                                                       # context length
    joint, ctx = Counter(), Counter()
    for i in range(c, len(train)):
        context = tuple(train[i - c:i])
        joint[context + (train[i],)] += 1
        ctx[context] += 1
    total = 0.0
    for i in range(c, len(val)):
        context = tuple(val[i - c:i])
        p = (joint[context + (val[i],)] + k) / (ctx[context] + k * V)
        total -= math.log(p)
    return total / (len(val) - c)
