import warnings

import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score

from solution import accuracy, confusion, macro_f1


def test_example():
    y, pred = [0, 0, 1, 1, 2], [0, 1, 1, 1, 0]
    assert np.asarray(confusion(y, pred, 3)).tolist() == [[1, 1, 0], [0, 2, 0], [1, 0, 0]], "rows are TRUE classes, columns PREDICTED."
    assert abs(accuracy(y, pred) - 0.6) < 1e-12, "Accuracy is correct predictions divided by total: 3 of 5 here, so 0.6."
    assert abs(macro_f1(y, pred, 3) - (0.5 + 0.8 + 0.0) / 3) < 1e-12, "F1 per class 0.5, 0.8, 0.0; macro = their plain mean."


def test_matches_sklearn_on_random_data():
    rng = np.random.default_rng(0)
    for k in (2, 3, 5):
        y = rng.integers(0, k, 300)
        pred = np.where(rng.random(300) < 0.6, y, rng.integers(0, k, 300))
        assert np.array_equal(confusion(y, pred, k), confusion_matrix(y, pred, labels=range(k))), f"confusion differs from sklearn (k={k})."
        assert abs(accuracy(y, pred) - accuracy_score(y, pred)) < 1e-12, f"accuracy differs from sklearn (k={k}): count the diagonal of the confusion matrix over all samples."
        want = f1_score(y, pred, average="macro", labels=range(k), zero_division=0)
        assert abs(macro_f1(y, pred, k) - want) < 1e-12, f"macro-F1 {macro_f1(y, pred, k):.6f}, sklearn says {want:.6f} (k={k})."


def test_class_never_predicted_gives_zero_without_warning():
    y = np.array([0, 0, 1, 1, 2, 2])
    pred = np.array([0, 0, 1, 1, 1, 0])           # class 2 is never predicted
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        got = macro_f1(y, pred, 3)
    assert not np.isnan(got), "a never-predicted class must not make macro-F1 nan."
    want = f1_score(y, pred, average="macro", labels=range(3), zero_division=0)
    assert abs(got - want) < 1e-12, f"macro-F1 {got:.6f}, expected {want:.6f}: class 2 has F1 0."


def test_absent_class_and_types():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        got = macro_f1([0, 1, 1], [0, 1, 1], 3)   # class 2 neither true nor predicted
    assert abs(got - 2 / 3) < 1e-12, "a class with no true and no predicted examples has F1 0 (denominator 0) and still counts."
    assert type(accuracy([1], [1])) is float and type(macro_f1([1], [1], 2)) is float, "return Python floats."
