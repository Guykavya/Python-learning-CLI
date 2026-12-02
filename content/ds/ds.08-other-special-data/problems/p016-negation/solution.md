## Approach

The rule is a tiny state machine with one counter. It turns the context "this word is negated" into a feature the model can weigh, which is what bigrams do implicitly for the pair "not X". The explicit version works for several words ahead (`scope`) and is cheaper than trigrams.

## Code

```python
import re


def negation_features(text, scope=1):
    out, left = [], 0
    for w in re.findall(r"[a-z0-9']+|[.,;:!?]", text.lower()):
        if w in ".,;:!?":
            left = 0
            continue
        if left > 0:
            out.append("not_" + w)
            left -= 1
        else:
            out.append(w)
        if w in ("not", "never"):
            left = scope
    return " ".join(out)
```

## Cost

`O(len(text))`.

## Another way

The chapter's fix is `TfidfVectorizer(ngram_range=(1, 2))`: the error on the negation slice falls from 0.616 to 0.036 and accuracy from 0.714 to 0.928. Explicit marking reaches the same level here and keeps the vocabulary small; on real text, scope rules need care ("not only ... but also", "no doubt"). **Re-measure after any fix**: it is a hypothesis until the slice table says so.
