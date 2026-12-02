## Approach

The heavy machinery (ingestion, hybrid search, reranking) is in the store; the answering step is a thin, testable layer that keeps the contract: every answer carries citations that point at a real file and page, and "not found" is an explicit, first-class outcome. Because the answerer is passed in, the same `ask` works with the extractive answerer or with `answer_with_llm` (p032) wrapped as `lambda q, s: answer_with_llm(llm, q, s)`.

## Code

```python
REFUSAL = "I could not find that in the library."


def ask(store, question, answerer, k=3):
    hits = store.search(question, k=k)
    sources = [{"n": i, "title": h["title"], "page": h["page"], "text": h["text"], "path": h["path"]} for i, h in enumerate(hits, start=1)]
    if not sources:
        return {"answer": REFUSAL, "answerable": False, "citations": [], "sources": []}
    a = answerer(question, sources)
    by_n = {s["n"]: s for s in sources}
    citations = [(by_n[n]["path"], by_n[n]["page"]) for n in a.citations] if a.answerable else []
    return {"answer": a.text, "answerable": a.answerable, "citations": citations, "sources": sources}
```

## Cost

One hybrid search and one answerer call.

## Another way

The chapter adds a command-line interface (`ingest` and `ask`), shows the closest sources on a refusal, and keeps a scoreboard over all its questions (answered right, wrong, refused). Extensions: return the quote with the citation, highlight it in the PDF, and log refused questions to find missing documents.
