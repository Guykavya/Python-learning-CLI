import numpy as np


def mean_longest_match(s, train, step=10, cap=80):
    """For start positions 0, step, 2*step, ... (while i < len(s) - cap): the length of the longest prefix of s[i:]
    (at most cap) that occurs verbatim in train, counted as 0 when it is shorter than 5. Returns the mean, or 0.0 if no start."""
    return 0.0                                                          # TODO
