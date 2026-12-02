import numpy as np


def confusion(y, pred, n_classes):
    """(n_classes, n_classes) int array, rows = true, columns = predicted."""
    cm = np.zeros((n_classes, n_classes), dtype=int)
    np.add.at(cm, (np.asarray(y), np.asarray(pred)), 1)
    return cm


def accuracy(y, pred):
    """Share of correct predictions, a Python float."""
    return float(np.mean(np.asarray(y) == np.asarray(pred)))


def macro_f1(y, pred, n_classes):
    """Mean over classes of 2TP / (2TP + FP + FN), 0 when the denominator is 0. No warnings."""
    cm = confusion(y, pred, n_classes)
    tp = np.diag(cm)
    fp, fn = cm.sum(0) - tp, cm.sum(1) - tp
    den = 2 * tp + fp + fn
    f1 = np.where(den > 0, 2 * tp / np.maximum(den, 1), 0.0)
    return float(f1.mean())
