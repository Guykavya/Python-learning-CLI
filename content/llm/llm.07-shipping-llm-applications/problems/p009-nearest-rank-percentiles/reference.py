import math


def percentile(values, p):
    if not values:
        raise ValueError("percentile of an empty list")
    if not 0 <= p <= 100:
        raise ValueError("p must be between 0 and 100")
    ordered = sorted(values)                     # a copy: the caller's list stays as it was
    rank = max(1, math.ceil(p * len(ordered) / 100))
    return ordered[rank - 1]
