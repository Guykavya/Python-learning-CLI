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
