import math

import pytest

from solution import dcg, user_metrics


def test_dcg():
    assert dcg([]) == 0 and abs(dcg([1, 0, 1]) - 1.5) < 1e-12, "dcg([1, 0, 1]) = 1/log2(2) + 0 + 1/log2(4) = 1.5: the discount at position p (0-based) is log2(p + 2)."
    assert abs(dcg([0, 1]) - 1 / math.log2(3)) < 1e-12, "the discount depends on the position: a hit at position 1 (0-based) is worth 1 / log2(3)."


def test_the_chapter_example():
    m = user_metrics(["A", "X", "B", "Y", "Z"], {"A", "B", "C"}, 5)
    assert abs(m["precision"] - 0.4) < 1e-12 and abs(m["recall"] - 2 / 3) < 1e-12 and m["hit"] == 1.0, "precision = hits / k, recall = hits / number of relevant items, hit = 1 if at least one hit; the chapter example has 2 hits in 5."
    assert abs(m["ndcg"] - (1 + 0.5) / (1 + 1 / math.log2(3) + 0.5)) < 1e-12, "NDCG = DCG of the list / DCG of the ideal list (min(3, 5) = 3 hits first)."


def test_a_perfect_list_and_an_empty_one():
    perfect = user_metrics(["A", "B", "C", "D"], {"A", "B", "C"}, 3)
    assert perfect["ndcg"] == pytest.approx(1.0) and perfect["precision"] == 1.0 and perfect["recall"] == 1.0, "hits first: NDCG 1."
    none = user_metrics(["X", "Y", "Z"], {"A"}, 3)
    assert none == {"precision": 0.0, "recall": 0.0, "hit": 0.0, "ndcg": 0.0}, "a list with no hits must give 0.0 for every metric (no division by zero for the ideal DCG)."
    worse = user_metrics(["X", "A"], {"A"}, 2)["ndcg"]
    assert abs(worse - 1 / math.log2(3)) < 1e-12, "the same hit one position lower is worth less: 1 / log2(3) = 0.631."


def test_edge_cases():
    m = user_metrics(["A"], {"A", "B"}, 3)
    assert abs(m["precision"] - 1 / 3) < 1e-12, "precision@k always divides by k, even when the list is shorter."
    assert abs(m["ndcg"] - 1 / (1 + 1 / math.log2(3))) < 1e-12, "the ideal list has min(2, 3) = 2 hits."
    empty = user_metrics(["A", "B"], set(), 2)
    assert empty["recall"] == 0.0 and empty["ndcg"] == 0.0, "no relevant items: recall and NDCG are 0 (no division by zero)."
    assert user_metrics(["X", "A", "B"], {"A", "B"}, 1)["hit"] == 0.0, "only the first k items count."
