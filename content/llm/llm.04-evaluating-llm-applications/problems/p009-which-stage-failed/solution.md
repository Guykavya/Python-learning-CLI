## Approach

A decision list from the earliest stage to the latest: if the right passage never arrived, no later stage could have succeeded, so that is the diagnosis even if the system also refused. Counting these labels over a dataset tells you where to work (problem p010).

## Code

```python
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

def diagnose(case, retrieved_doc_ids, correct, refused):
    if not case.answerable:
        return "correct_refusal" if refused else "false_answer"
    if correct:
        return "ok"
    if case.gold_doc not in retrieved_doc_ids:
        return "retrieval"
    return "false_refusal" if refused else "generation"
```

## Cost

`O(1)`.

## Another way

The chapter's 2×2 table (retrieval hit/miss × correct/wrong) is this decision list without the refusal split; separating `false_refusal` from `generation` matters because their fixes differ (a coverage threshold versus the answer logic).
