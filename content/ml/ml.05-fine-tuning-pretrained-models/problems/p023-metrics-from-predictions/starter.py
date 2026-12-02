import numpy as np


def confusion(y, pred, n_classes):
    """(n_classes, n_classes) int array, rows = true, columns = predicted."""
    return np.zeros((n_classes, n_classes), dtype=int)


def accuracy(y, pred):
    """Share of correct predictions, a Python float."""
    raise NotImplementedError("accuracy")


def macro_f1(y, pred, n_classes):
    """Mean over classes of 2TP / (2TP + FP + FN), 0 when the denominator is 0. No warnings."""
    raise NotImplementedError("macro_f1")
