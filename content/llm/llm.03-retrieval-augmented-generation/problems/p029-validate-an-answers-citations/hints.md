## Hint 1

The first three checks **return** at once (later checks would make no sense); the last three **collect**. What is `cited_text`, and why must quotes and numbers be checked against the cited sources only, not all sources?

## Hint 2

```text
by_n = {s["n"]: s};  unknown = [c for c in cites if c not in by_n]
cited = " ".join(by_n[c]["text"] for c in cites)
quotes: _norm(q) in _norm(cited);  numbers: _numbers(answer) - _numbers(cited);  support: |words(answer) & words(cited)| / |words(answer)|
```
