## Approach

Precision punishes extra words, recall punishes missing ones; F1 balances them. Counting occurrences (a multiset) stops a repeated word from matching one reference word many times.

## Code

```python
import re
from collections import Counter


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())



def token_f1(pred, gold):
    p, g = Counter(words(pred)), Counter(words(gold))
    if not p and not g:
        return 1.0
    common = sum((p & g).values())
    if not p or not g or common == 0:
        return 0.0
    precision, recall = common / sum(p.values()), common / sum(g.values())
    return 2 * precision * recall / (precision + recall)
```

## Cost

`O(words)`.

## Another way

The chapter's blind-spot table: a correct paraphrase ("Items can be sent back within 30 days.") scores 0.36 while a **wrong** near-copy ("within 60 days") scores 0.93. Token F1 is a cheap tripwire for big changes, never a measure of correctness (problem p014).
