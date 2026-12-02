## Approach

Near-duplicates are found with a cheap word-overlap measure and a threshold; **duplicate facts** are found exactly by their gold answer. Both protect the headline number from being inflated by one fact asked twice. Hand-written cases win: they are the ones written from real users' words.

## Code

```python
import re


from dataclasses import dataclass


@dataclass(frozen=True)
class EvalCase:
    id: str
    question: str
    answerable: bool
    gold_doc: str | None = None
    gold_phrase: str | None = None
    tags: tuple = ()
    source: str = "hand"                 # "hand" or "synthetic"


def tokens(text: str) -> set:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def near_duplicates(cases, threshold: float = 0.8) -> list[tuple[str, str, float]]:
    out = []
    for i, a in enumerate(cases):
        for b in cases[i + 1:]:
            ta, tb = tokens(a.question), tokens(b.question)
            jac = len(ta & tb) / len(ta | tb) if ta | tb else 0.0
            if jac >= threshold:
                out.append((a.id, b.id, round(jac, 2)))
    return out

def drop_duplicates_of(hand, synthetic):
    """Remove synthetic cases that ask for the same fact (same gold document and phrase) as a hand-written case.
    Otherwise one fact is counted twice and the system's score on it counts double. Returns (kept, removed)."""
    seen = {(c.gold_doc, c.gold_phrase) for c in hand if c.answerable}
    kept = [c for c in synthetic if not (c.answerable and (c.gold_doc, c.gold_phrase) in seen)]
    return kept, [c for c in synthetic if c not in kept]
```

## Cost

`O(cases²)` for the pairs, fine for hundreds of cases.

## Another way

For thousands of cases use MinHash or embeddings to find candidates. Keep a human in the loop for the borderline pairs: two questions can share most words and still ask different things ("Can I return X?" versus "Can I not return X?").
