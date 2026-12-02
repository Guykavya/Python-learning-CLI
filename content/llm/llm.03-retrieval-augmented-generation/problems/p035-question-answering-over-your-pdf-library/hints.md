## Hint 1

Three small steps: turn the hits into numbered sources (keep the file name), let the answerer choose, then map its source **numbers** back to `(file, page)`. What should happen when the search finds nothing?

## Hint 2

```text
sources = [{"n": i, "title", "page", "text", "path"} for i, h in enumerate(hits, 1)];  if not sources: return the refusal dict
a = answerer(question, sources);  by_n = {s["n"]: s};  citations = [(by_n[n]["path"], by_n[n]["page"]) for n in a.citations] if a.answerable else []
```
