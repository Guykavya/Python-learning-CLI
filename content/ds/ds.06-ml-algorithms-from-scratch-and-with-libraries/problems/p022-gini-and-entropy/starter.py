import numpy as np


def gini(counts):
    p = np.asarray(counts, float) / np.sum(counts)
    return 1 - np.sum(p)


def entropy(counts):
    p = np.asarray(counts, float) / np.sum(counts)
    return -np.sum(p * np.log(p))
