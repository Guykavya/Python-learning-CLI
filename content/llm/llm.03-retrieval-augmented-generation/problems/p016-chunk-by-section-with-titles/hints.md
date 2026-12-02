## Hint 1

Build a list of `(heading, text, page)` pieces first, one branch per strategy; then turn the list into `Chunk`s in one loop with `enumerate`. Where does the page number come from?

## Hint 2

```text
fixed: pieces = [("", t, 1) for t in chunk_fixed(" ".join(texts), size, overlap)]
else: for page, (heading, text) in enumerate(sections, start=1): parts = [text] if strategy == "section" and len(text) <= size else chunk_sentences(text, size, overlap)
Chunk(f"{doc['id']}:{i}", doc["id"], text, f"{title}. {heading}. {text}" if with_title else text, page, heading, meta)
```
