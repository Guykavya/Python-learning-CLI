## Approach

Support is a **recall of the answer in the evidence**, and it is deliberately harsh on numbers: a wrong figure looks like a near-copy to word-overlap metrics (problem p002), but here it zeroes the score. It catches invented claims (D: "refunds are paid in cash") that a gold-phrase check misses.

## Code

```python
import re
from collections import Counter


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())


STOP = {"a", "an", "the", "is", "are", "of", "to", "in", "and", "or", "it", "for", "on", "with", "that", "this", "be", "by", "at"}


def support_score(answer: str, sources: list[str]) -> float:
    """Faithfulness proxy: share of the answer's content words that appear in the cited sources. Numbers that do NOT appear
    in the sources count as total failure (0.0), because an invented figure is the worst kind of unsupported claim."""
    src = set(words(" ".join(sources)))
    content = [w for w in words(answer) if w not in STOP]
    if not content:
        return 1.0
    if any(re.fullmatch(r"-?\d+(?:\.\d+)?", w) and w not in src for w in content):
        return 0.0
    return sum(w in src for w in content) / len(content)
```

## Cost

`O(words)`.

## Another way

The chapter's numbers: A 1.00, B 0.57 (a correct paraphrase scores lowish: `sent`, `back` are not in the source), C 0.00, D 0.50, E 0.00. So support catches unsupported additions but also penalises honest paraphrase and refusals: use it alongside correctness, not instead.
