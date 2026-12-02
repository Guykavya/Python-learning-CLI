import numpy as np


def pairwise_sq_dist(A, B):
    out = np.zeros((len(A), len(B)))
    for i in range(len(A)):
        for j in range(len(B)):
            out[i, j] = np.sum(A[i] - B[j]) ** 2
    return out
