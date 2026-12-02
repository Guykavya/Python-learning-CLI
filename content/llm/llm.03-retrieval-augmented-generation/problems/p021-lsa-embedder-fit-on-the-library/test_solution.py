import numpy as np
import pytest

from solution import LSAEmbedder

DOCS = ["refund money back reimburse", "refund reimburse payment", "money back payment refund",
        "tent pole stake", "tent fly waterproof", "stake pole fly"]


def test_words_that_occur_together_end_up_close():
    e = LSAEmbedder(2).fit(DOCS)
    v = e.embed(["refund", "reimburse", "tent", "pole"])
    assert v[0] @ v[1] > 0.9, "refund and reimburse appear in the same documents: their vectors point the same way."
    assert abs(v[0] @ v[2]) < 0.2, "refund and tent never share a document: nearly orthogonal."
    assert v[2] @ v[3] > 0.9, "tent and pole appear in the same documents, so their vectors must point the same way (check the SVD and the unit-length step)."


def test_a_query_matches_a_passage_through_a_related_word():
    e = LSAEmbedder(2).fit(DOCS)
    q, docs = e.embed(["will you reimburse me"])[0], e.embed(DOCS)
    assert int(np.argmax(docs @ q)) in (0, 1, 2), "the money documents, not the tent ones."
    assert (docs @ q)[[0, 1, 2]].min() > (docs @ q)[[3, 4, 5]].max(), "A money query must score every money document above every tent document: embed the query with the same idf weighting and components."


def test_shapes_dim_cap_and_unit_rows():
    e = LSAEmbedder(48).fit(DOCS)
    assert e.components.shape[0] <= len(DOCS), "dim is capped by what the SVD can give (here 6 documents)."
    v = e.embed(DOCS)
    assert v.shape == (6, e.components.shape[0]) and np.allclose(np.linalg.norm(v, axis=1), 1.0), "embed must return one row per text with components.shape[0] columns, each row of unit length."
    assert e.vocab["back"] == 0 and list(e.vocab) == sorted(e.vocab), "the vocabulary is the sorted set of words."


def test_unknown_words_give_a_zero_vector():
    e = LSAEmbedder(2).fit(DOCS)
    v = e.embed(["banana kiwi", ""])
    assert not v.any() and not np.isnan(v).any(), "no known word: a zero row (no nan)."


def test_idf_formula():
    e = LSAEmbedder(2).fit(DOCS)
    assert e.idf[e.vocab["refund"]] == pytest.approx(np.log(7 / 4) + 1), "refund is in 3 of 6 documents: log((1 + 6) / (1 + 3)) + 1."
    assert e.idf[e.vocab["waterproof"]] == pytest.approx(np.log(7 / 2) + 1), "idf must be log((1 + n_docs) / (1 + df)) + 1 for every word: 'waterproof' is in 1 of 6 documents."


def test_save_and_load_give_identical_vectors(tmp_path):
    e = LSAEmbedder(3).fit(DOCS)
    prefix = str(tmp_path / "lsa")
    e.save(prefix)
    assert (tmp_path / "lsa.npz").exists() and (tmp_path / "lsa.json").exists(), "save must write both prefix.npz (the arrays) and prefix.json (the vocabulary)."
    again = LSAEmbedder.load(prefix)
    np.testing.assert_allclose(again.embed(DOCS + ["refund tent"]), e.embed(DOCS + ["refund tent"]), err_msg="a loaded model must embed exactly like the saved one.")
