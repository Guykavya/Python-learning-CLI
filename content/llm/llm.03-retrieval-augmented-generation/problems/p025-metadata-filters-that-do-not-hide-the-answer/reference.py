def filtered_search(chunks, query, scorer, k=3, *, doc_type=None, year_from=None):
    allowed = [c for c in chunks
               if (doc_type is None or c["type"] == doc_type)
               and (year_from is None or (c["year"] is not None and c["year"] >= year_from))]
    if not allowed:
        return {"results": [], "reason": "no document matches the filters"}
    scored = [(scorer(query, c["text"]), i, c["id"]) for i, c in enumerate(allowed)]
    hits = [cid for s, i, cid in sorted(scored, key=lambda t: (-t[0], t[1])) if s > 0][:k]
    if not hits:
        return {"results": [], "reason": "no matching text"}
    return {"results": hits, "reason": None}
