# Question answering over your PDF library

Chapter section 8 (the module project). This problem is the module's `build` assessment. The tests give you the chapter's complete `LibraryStore` (in `conftest.py`: PDFs → cleaned pages → section chunks with titles → FTS5 keyword index + LSA vectors → hybrid search with fusion and reranking) and its extractive answerer. You write the step that turns a question into a **cited answer or an honest refusal**:

`ask(store, question, answerer, k=3)` returning a dict `{"answer", "answerable", "citations", "sources"}`:

1. `hits = store.search(question, k=k)` (a list of dicts with `title`, `page`, `text`, `path` and more);
2. `sources = [{"n": i, "title": h["title"], "page": h["page"], "text": h["text"], "path": h["path"]} for i, h in enumerate(hits, start=1)]`;
3. if there are no sources, return a refusal at once: `answer` = `"I could not find that in the library."`, `answerable` False, `citations` `[]`, `sources` `[]` (the answerer is not called);
4. else `a = answerer(question, sources)` (an object with `text`, `answerable` and `citations`, a list of source numbers);
5. return `answer = a.text`, `answerable = a.answerable`, `citations = [(path, page) of each cited source]` (empty for a refusal) and the `sources`.

The tests build the fictional Kestrel library as PDFs (22 documents, each section one page, with a running footer), add a **poisoned** PDF that tries to instruct the system, and check: five answerable questions cite the right file and page, two unanswerable questions are refused, the poisoned text never becomes an answer to a refund question, and a citation always points at a real source.

**The library in these problems is fictional** (the chapter's Kestrel Outdoor Gear documents and small documents written for the tests). No model is called: answers come from the chapter's extractive answerer or from **scripted** replies written by the course.

## What to hand in besides the tests (chapter section 8.4)

Ingest a folder of your own PDFs (or the generated Kestrel ones), ask ten questions including three the library cannot answer, and write down which were answered, refused, and wrong, with the cited pages.
