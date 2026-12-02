# Metadata filters that do not hide the answer

Chapter section 6.3. Filters ("only policies", "only documents from 2025 on") are useful and dangerous: applied in the wrong place they silently hide the answer, and an empty result without a reason looks like "the library does not know".

Write `filtered_search(chunks, query, scorer, k=3, *, doc_type=None, year_from=None)` returning `{"results": [chunk ids], "reason": None or a short text}`:

- `chunks` is a list of dicts `{"id", "text", "type", "year"}` (`year` may be `None`); `scorer(query, text)` returns a float (0 = no match);
- **filter first**: keep a chunk only if `doc_type is None or chunk["type"] == doc_type`, and `year_from is None or (chunk["year"] is not None and chunk["year"] >= year_from)` (a chunk without a year is excluded **only** when a year filter is set);
- if no chunk passes the filters: `{"results": [], "reason": "no document matches the filters"}` (never fall back to the unfiltered results);
- otherwise score the remaining chunks, keep those with a score above 0, best first, **ties in the original order**, at most `k`; if none scores above 0: `{"results": [], "reason": "no matching text"}`; else `reason` is `None`.
