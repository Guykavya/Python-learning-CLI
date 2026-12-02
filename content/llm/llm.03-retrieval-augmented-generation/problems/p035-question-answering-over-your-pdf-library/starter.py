REFUSAL = "I could not find that in the library."


def ask(store, question, answerer, k=3):
    hits = store.search(question, k=k)
    a = answerer(question, hits)
    return {"answer": a.text, "answerable": True, "citations": [], "sources": hits}
