# Hybrid retrieval end to end

Chapter section 6. Keyword search finds exact terms (codes, numbers, names); vector search finds meaning (paraphrases). Combine them, then **rerank** the shortlist. `starter.py` gives the chapter's `tokenize`, `BM25`, `VectorIndex` and `rrf`. Write:

1. `rerank_features(query, text, title="")` and `rerank_score(query, text, title="")` exactly as traced in problem p026: with `q = tokenize(query)`, `t = tokenize(text)` and `tset = set(t) | set(tokenize(title))`: **coverage** = share of the distinct query terms in `tset`; **bigrams** = share of the query's adjacent term pairs that are adjacent pairs of `t`; **title** = share of the distinct query terms in the title's terms; **numbers** = share of the query's number terms (terms whose first character after an optional `-` is a digit) in `tset`, 0 if the query has none. All four are 0 for a query without terms. The score is `1.0·coverage + 0.6·bigrams + 0.4·title + 0.3·numbers`.
2. `HybridRetriever(chunks, embedder, pool=10)`: `chunks` is a list of dicts `{"id", "title", "text"}`; the **indexed text** of a chunk is `f"{title}. {text}"`. Build a `BM25` over the indexed texts and a `VectorIndex` over `embedder.embed(indexed texts)` (`embedder.embed(list_of_texts)` returns one vector per text). Methods:
   - `keyword(query)`: chunk positions from `bm25.search(query, pool)`;
   - `vector(query)`: positions from the vector index search of `embedder.embed([query])[0]` with `k = pool`, keeping only similarities **above 0**;
   - `search(query, k=3)`: fuse the two lists with `rrf([keyword, vector])`, keep the first `pool` positions, sort them by `rerank_score(query, text, title)` descending (**ties keep the fused order**), and return the **chunk ids** of the first `k`.

The tests use a small library and a "concept" embedder that knows a handful of synonyms but no codes or numbers, with 8 questions: keyword search alone finds 4 of the answers in its top 3, vector search alone 6, and the hybrid must find all 8.

**The library in these problems is fictional** (the chapter's Kestrel Outdoor Gear documents and small documents written for the tests). No model is called: answers come from the chapter's extractive answerer or from **scripted** replies written by the course.
