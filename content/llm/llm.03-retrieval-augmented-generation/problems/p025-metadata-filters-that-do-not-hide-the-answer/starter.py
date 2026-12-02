def filtered_search(chunks, query, scorer, k=3, *, doc_type=None, year_from=None):
    ranked = sorted(chunks, key=lambda c: -scorer(query, c["text"]))[:k]
    results = [c["id"] for c in ranked if (doc_type is None or c["type"] == doc_type)]
    return {"results": results, "reason": None}
