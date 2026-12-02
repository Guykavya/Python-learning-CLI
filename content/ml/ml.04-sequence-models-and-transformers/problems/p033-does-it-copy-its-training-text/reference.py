import numpy as np


def mean_longest_match(s, train, step=10, cap=80):
    """For start positions 0, step, 2*step, ... (while i < len(s) - cap): the length of the longest prefix of s[i:]
    (at most cap) that occurs verbatim in train, counted as 0 when it is shorter than 5. Returns the mean, or 0.0 if no start."""
    best = []
    for i in range(0, len(s) - cap, step):
        n = 5
        while n < cap and s[i:i + n + 1] in train:
            n += 1
        best.append(n if s[i:i + n] in train else 0)
    return float(np.mean(best)) if best else 0.0
