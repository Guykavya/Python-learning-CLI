## Hint 1

Three steps with a check after each: filter (anything left?), score and keep positive scores (anything left?), sort and cut. Why must the filter come before the cut to `k`?

## Hint 2

```text
allowed = [c for c in chunks if type ok and year ok];  if not allowed: return {"results": [], "reason": "no document matches the filters"}
scored = sorted(((scorer(q, c["text"]), i, c["id"]) ...), key=(-score, i));  hits = [id for s, i, id in scored if s > 0][:k]
```
