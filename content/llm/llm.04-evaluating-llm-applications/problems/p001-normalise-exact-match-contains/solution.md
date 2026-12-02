## Approach

Reduce both texts to the same canonical form, then compare. The canonical form decides what counts as "the same answer": here case, punctuation and spacing do not matter, numbers stay whole. `contains_phrase` is the check the chapter uses as its primary correctness test: does the answer contain the gold phrase?

## Code

```python
import re
from collections import Counter


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())


def normalise(text: str) -> str:
    return " ".join(words(text))



def exact_match(pred, gold):
    return normalise(pred) == normalise(gold)


def contains_phrase(pred, phrase):
    return normalise(phrase) in normalise(pred)
```

## Cost

`O(len(text))`.

## Another way

SQuAD-style normalisation also drops articles (`a`, `an`, `the`); the chapter does not, and `1,000` versus `1000` needs an extra rule if your gold answers contain thousands separators. Whatever you choose, apply the same normalisation to gold and prediction and **write it down**: it is part of the metric.
