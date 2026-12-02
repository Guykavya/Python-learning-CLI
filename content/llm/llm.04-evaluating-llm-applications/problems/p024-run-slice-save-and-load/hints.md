## Hint 1

`run_eval` is a loop that fills a row per case and wraps the rows with the run's identity (label, configuration, dataset fingerprint). `values` and `summarize` read the rows back. Why is `None` different from 0 for a score such as `retrieval_hit`?

## Hint 2

```text
chunk_text = {c.id: c.text for c in system.chunks};  doc_text = {d["id"]: " ".join(t for _, t in d["sections"])}
row = {id, tags: list(tags), answerable, answer, refused, retrieved, scores: score_case(case, result, chunk_text, doc_text)}
values: {r["id"]: r["scores"][m] for r in cases if score is not None and (tag is None or tag in r["tags"])};  summarize: n, mean, Wilson ci for BINARY
```
