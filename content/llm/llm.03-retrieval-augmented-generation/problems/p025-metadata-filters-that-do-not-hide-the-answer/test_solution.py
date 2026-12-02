from solution import filtered_search


def overlap(query, text):
    return float(len(set(query.lower().split()) & set(text.lower().split())))


CHUNKS = [
    {"id": "faq-1", "text": "refund refund refund policy questions", "type": "faq", "year": 2025},
    {"id": "faq-2", "text": "refund policy shipping questions", "type": "faq", "year": 2025},
    {"id": "faq-3", "text": "refund policy questions", "type": "faq", "year": 2024},
    {"id": "pol-1", "text": "refund within 7 days", "type": "policy", "year": 2025},
    {"id": "pol-2", "text": "refund policy archive", "type": "policy", "year": 2019},
    {"id": "pol-3", "text": "refund policy draft", "type": "policy", "year": None},
]


def test_no_filter():
    out = filtered_search(CHUNKS, "refund policy questions", overlap)
    assert out == {"results": ["faq-1", "faq-2", "faq-3"], "reason": None}, f"got {out}"


def test_the_filter_is_applied_before_ranking():
    out = filtered_search(CHUNKS, "refund policy questions", overlap, doc_type="policy")
    assert out["results"] == ["pol-2", "pol-3", "pol-1"], "the three FAQ chunks are the best overall; filter first or the policies never reach the top 3."
    assert out["reason"] is None, "A successful search must have reason None."


def test_a_chunk_without_a_year_is_excluded_only_by_a_year_filter():
    assert "pol-3" in filtered_search(CHUNKS, "refund policy", overlap, k=10, doc_type="policy")["results"], "With only a type filter, a chunk with no year must stay: only a year filter may exclude it."
    out = filtered_search(CHUNKS, "refund policy", overlap, k=10, doc_type="policy", year_from=2020)
    assert out["results"] == ["pol-1"], "year_from 2020: 2019 is too old and None cannot prove it is recent enough."


def test_an_impossible_filter_says_so():
    out = filtered_search(CHUNKS, "refund", overlap, doc_type="manual")
    assert out == {"results": [], "reason": "no document matches the filters"}, "never fall back to the unfiltered results: say why there is nothing."
    out = filtered_search(CHUNKS, "refund", overlap, doc_type="policy", year_from=2030)
    assert out["results"] == [] and out["reason"] == "no document matches the filters", "When the filters leave nothing, return no results and the reason 'no document matches the filters'."


def test_no_matching_text_is_a_different_reason():
    out = filtered_search(CHUNKS, "tent poles", overlap, doc_type="faq")
    assert out == {"results": [], "reason": "no matching text"}, "the filter kept chunks, but none matches the query."


def test_k_and_ties():
    out = filtered_search(CHUNKS, "refund", overlap, k=2)
    assert out["results"] == ["faq-1", "faq-2"], "all six score 1 for 'refund': ties keep the original order, then cut to k."
