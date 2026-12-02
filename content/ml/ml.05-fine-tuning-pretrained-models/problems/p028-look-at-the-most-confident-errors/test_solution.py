import numpy as np

from solution import top_errors

TEXTS = ["great", "awful", "fine", "meh"]
PROBS = np.array([[0.1, 0.9], [0.2, 0.8], [0.6, 0.4], [0.2, 0.8]])
Y = [1, 0, 1, 0]


def test_example():
    got = top_errors(TEXTS, PROBS, Y, k=2)
    want = [{"index": 1, "text": "awful", "label": 0, "pred": 1, "confidence": 0.8},
            {"index": 3, "text": "meh", "label": 0, "pred": 1, "confidence": 0.8}]
    assert got == want, f"got {got}: only errors, confidence high to low, ties by index."


def test_order_and_k():
    texts = [f"t{i}" for i in range(6)]
    probs = np.array([[0.3, 0.7], [0.05, 0.95], [0.9, 0.1], [0.4, 0.6], [0.2, 0.8], [0.45, 0.55]])
    y = [0, 0, 1, 1, 0, 0]
    got = top_errors(texts, probs, y, k=3)
    assert [e["index"] for e in got] == [1, 2, 4], "errors are 0 (0.7), 1 (0.95), 2 (0.9), 4 (0.8), 5 (0.55): the top 3 by confidence."
    assert all(type(e["index"]) is int and type(e["confidence"]) is float for e in got), "use Python int and float."
    assert len(top_errors(texts, probs, y, k=10)) == 5, "with fewer than k errors, return them all."


def test_no_errors_and_three_classes():
    assert top_errors(["a"], np.array([[0.2, 0.8]]), [1], k=3) == [], "no error: empty list."
    p = np.array([[0.1, 0.2, 0.7], [0.5, 0.3, 0.2]])
    got = top_errors(["x", "y"], p, [0, 0], k=5)
    assert got == [{"index": 0, "text": "x", "label": 0, "pred": 2, "confidence": 0.7}], "pred is argmax, confidence the max probability."
