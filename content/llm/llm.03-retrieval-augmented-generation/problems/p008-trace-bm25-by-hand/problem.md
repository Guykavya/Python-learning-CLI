# Trace BM25 by hand

Chapter section 3.1. The program below is BM25 on a three-document toy library, with a plain `split()` tokenizer. Hand-trace it and write **every line it prints**, in order, in `answer.txt`. Use `ln(1.6) = 0.470004` and `ln(8/3) = 0.980829`.

```python
import math
from collections import Counter

docs = ["red apple", "green apple", "red car"]
toks = [d.split() for d in docs]
n = len(toks)
avg = sum(len(t) for t in toks) / n
df = Counter(w for t in toks for w in set(t))
idf = {w: math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5)) for w in df}
for w in ("red", "green", "car"):
    print(f"idf({w}) = {idf[w]:.3f}")

def score(query, i, k1=1.5, b=0.75):
    s = 0.0
    for w in set(query.split()):
        tf = toks[i].count(w)
        if tf:
            norm = 1 - b + b * len(toks[i]) / avg
            s += idf[w] * tf * (k1 + 1) / (tf + k1 * norm)
    return s

for q in ("red apple", "green car"):
    ranked = sorted(range(n), key=lambda i: -score(q, i))
    print(q, "->", [(i, round(score(q, i), 3)) for i in ranked if score(q, i) > 0])
```

## Example

`df["apple"]` is 2 (documents 0 and 1), so `idf("apple") = ln(1 + 1.5 / 2.5) = ln(1.6) = 0.470`.

## After you answer

Why does `green` get a higher IDF than `red`? Why is every document's length factor exactly 1 here, and what does that make each term's contribution equal to?
