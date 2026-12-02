import pytest

from solution import accuracy, keyword_baseline, majority_baseline

POS, NEG = {"great", "fun", "lovely"}, {"dull", "awful", "boring"}


def test_accuracy():
    assert accuracy([1, 0, 1, 1], [1, 1, 1, 0]) == 0.5, "accuracy is (number of equal positions) / n."
    with pytest.raises(ValueError):
        accuracy([1, 0], [1])
    with pytest.raises(ValueError):
        accuracy([], [])


def test_majority_uses_training_labels():
    assert majority_baseline([1, 1, 0], [0, 1, 1, 1]) == 0.75, "the training majority is 1; it is right on 3 of 4 test labels."
    assert majority_baseline([0, 0, 0, 1], [1, 1, 1, 0]) == 0.25, (
        "the majority must come from y_train (0), not from y_test (1): the baseline may not see the test answers.")


def test_majority_tie_takes_smallest_label():
    assert majority_baseline([2, 1, 1, 2], [1, 2, 2]) == pytest.approx(1 / 3), "on a tie predict the smallest label (1 here)."


def test_keyword_rules():
    texts = ["Great fun!", "dull, dull, but great", "no idea", "AWFUL. boring", "lovely and dull"]
    assert keyword_baseline(texts, POS, NEG) == [1, 0, 1, 0, 1], (
        "lower-case, strip .,!? from the ends of each word, count EVERY occurrence; ties (and no keyword) predict 1.")


def test_keyword_baseline_accuracy_on_inline_data():
    texts = ["what a lovely film", "boring and long", "fun but dull", "the acting was great", "awful awful awful", "fine"]
    y = [1, 0, 0, 1, 0, 0]
    assert accuracy(keyword_baseline(texts, POS, NEG), y) == pytest.approx(4 / 6), (
        "expected 4 of 6 right: 'fun but dull' is a tie (predicted 1) and 'fine' has no keyword (predicted 1).")
