import math

import pytest

from solution import BM25

TOY = ["red apple", "green apple", "red car"]


def term(idf, tf, dl, avg, k1=1.5, b=0.75):
    return idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avg))


def test_idf_and_hand_checked_scores():
    bm = BM25(TOY)
    lo, hi = math.log(1.6), math.log(8 / 3)
    assert bm.scores("red apple") == pytest.approx([2 * lo, lo, lo], abs=1e-12), "idf = log(1 + (n - df + 0.5) / (df + 0.5)); equal lengths, tf = 1, so each term adds its idf."
    assert bm.scores("green car") == pytest.approx([0.0, hi, hi], abs=1e-12), "A term adds its idf only to documents that contain it: check the document frequency of 'green' and 'car'."
    assert bm.scores("purple") == [0.0, 0.0, 0.0], "A query word that is in no document must give 0.0 for every document: do not divide by zero or add its idf."


def test_search_order_ties_and_zero_scores():
    bm = BM25(TOY)
    assert [i for i, _ in bm.search("green car")] == [1, 2], "equal scores: the lower index first."
    assert [i for i, _ in bm.search("red apple", k=2)] == [0, 1], "search with k=2 must return only the two best document indexes, best first."
    assert bm.search("purple") == [], "documents with score 0 are not results."


def test_repeated_query_terms_count_once():
    bm = BM25(TOY)
    assert bm.scores("red red red") == bm.scores("red"), "score each DISTINCT query term once."


def test_term_frequency_and_length_normalisation():
    texts = ["tent tent tent", "tent stove", "stove fuel lamp rope bag tent"]
    bm = BM25(texts)
    toks = [["tent"] * 3, ["tent", "stove"], ["stove", "fuel", "lamp", "rope", "bag", "tent"]]
    avg = sum(map(len, toks)) / 3
    idf = math.log(1 + (3 - 3 + 0.5) / (3 + 0.5))
    want = [term(idf, 3, 3, avg), term(idf, 1, 2, avg), term(idf, 1, 6, avg)]
    assert bm.scores("tent") == pytest.approx(want, rel=1e-12), "tf with saturation (k1) and the length factor (b)."
    assert bm.scores("tent")[1] > bm.scores("tent")[2], "the same single mention scores higher in the shorter document."
    flat = BM25(texts, b=0.0)
    assert flat.scores("tent")[1] == pytest.approx(flat.scores("tent")[2]), "with b = 0 the length does not matter."


def test_stemming_is_used_on_both_sides():
    bm = BM25(["Refunds are paid in 7 days", "Tents are waterproof"])
    assert bm.search("refund")[0][0] == 0, "The query 'refund' must match 'Refunds': stem the query the same way as the documents."
