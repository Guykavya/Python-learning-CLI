import math

import pytest

from solution import ndcg_at_k, recall_at_k, reciprocal_rank

R, REL = [3, 1, 2, 5], {2, 5}


def test_recall_is_a_hit_rate():
    assert recall_at_k(R, REL, 1) == 0.0 and recall_at_k(R, REL, 3) == 1.0, "1.0 as soon as ONE relevant id is in the top k."
    assert recall_at_k(R, REL, 4) == 1.0, "two relevant ids found is still 1.0 in the hit-rate form."


def test_reciprocal_rank():
    assert reciprocal_rank(R, REL) == pytest.approx(1 / 3), "the first relevant id is at rank 3 (ranks start at 1)."
    assert reciprocal_rank([5, 2], REL) == 1.0 and reciprocal_rank([7, 8], REL) == 0.0, "Reciprocal rank is 1.0 when the first result is relevant and 0.0 when no result is relevant."


def test_ndcg_hand_checked():
    want = (1 / math.log2(4) + 1 / math.log2(5)) / (1 / math.log2(2) + 1 / math.log2(3))
    assert ndcg_at_k(R, REL, 4) == pytest.approx(want), "DCG over positions 2 and 3, ideal with both relevant ids at the top."
    assert ndcg_at_k([2, 5, 1], REL, 2) == pytest.approx(1.0), "the ideal ranking scores 1."
    assert ndcg_at_k(R, REL, 2) == 0.0, "When no relevant id is in the top k, nDCG must be 0.0."


def test_ideal_is_limited_by_k():
    assert ndcg_at_k([9, 2], {2, 5, 7}, 1) == 0.0, "A relevant id outside the top k adds nothing, so nDCG must be 0.0 here."
    assert ndcg_at_k([2], {2, 5, 7}, 1) == pytest.approx(1.0), "with k = 1 the ideal has ONE relevant item, not three."


def test_edge_cases():
    assert recall_at_k(R, set(), 3) == 0.0 and reciprocal_rank(R, set()) == 0.0 and ndcg_at_k(R, set(), 3) == 0.0, "no relevant ids: 0.0, never a division by zero."
    assert recall_at_k([], REL, 5) == 0.0 and recall_at_k([5], REL, 10) == 1.0, "k may be larger than the ranking."
