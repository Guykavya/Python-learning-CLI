# Length normalisation: what `b` does

Chapter section 3.1. A short document and a long one both mention the query term **once**. Which should rank first? BM25's `b` decides. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Use `ln(1.6) = 0.470004`.

```python
import math

docs = ["tent sale", "tent pole stake rope bag cord", "stove fuel"]
toks = [d.split() for d in docs]
n = len(toks)
avg = sum(len(t) for t in toks) / n
df = sum("tent" in t for t in toks)
idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
print(f"avg length {avg:.3f}, idf(tent) {idf:.3f}")
k1 = 1.5
for b in (0.0, 0.75):
    out = []
    for i, t in enumerate(toks):
        tf = t.count("tent")
        if tf:
            norm = 1 - b + b * len(t) / avg
            out.append((i, idf * tf * (k1 + 1) / (tf + k1 * norm), norm))
    out.sort(key=lambda r: -r[1])
    print(f"b={b}: " + ", ".join(f"doc {i} score {s:.3f} (length factor {nm:.2f})" for i, s, nm in out))
```

## Example

With `b = 0` the length factor is `1 − 0 + 0 = 1` for every document, whatever its length.

## After you answer

Why is a single match in a 2-word document stronger evidence than a single match in a 6-word document? When could that be the wrong conclusion?
