import pytest

from solution import rrf


def test_hand_checked():
    out = rrf([[1, 2, 3], [3, 1]])
    assert [i for i, _ in out] == [1, 3, 2], "Fuse by summing 1/(k+rank) over the rankings, best score first: item 1 is high in both lists, item 3 only second in one."
    assert [s for _, s in out] == pytest.approx([1 / 61 + 1 / 62, 1 / 63 + 1 / 61, 1 / 62]), "sum 1 / (k + rank) over the rankings, ranks from 1."


def test_an_item_in_one_list_still_counts():
    out = dict(rrf([["a", "b"], ["c"]]))
    assert set(out) == {"a", "b", "c"} and out["c"] == pytest.approx(1 / 61), "An item that appears in only one ranking must still be in the result with its own 1/(k+rank) score."


def test_ties_are_broken_by_id():
    assert [i for i, _ in rrf([[2, 1], [1, 2]])] == [1, 2], "1 and 2 have equal scores: the lower id first."
    assert [i for i, _ in rrf([[1, 2], [2, 1]])] == [1, 2], "...whatever the order of the input lists."


def test_small_k_rewards_the_top_more():
    big = dict(rrf([["x", "y"], ["y", "z"]], k=60))
    small = dict(rrf([["x", "y"], ["y", "z"]], k=1))
    assert small["x"] / small["z"] > big["x"] / big["z"], "a smaller k makes rank 1 count much more than rank 2."
    assert rrf([]) == [], "rrf of no rankings must be an empty list."
