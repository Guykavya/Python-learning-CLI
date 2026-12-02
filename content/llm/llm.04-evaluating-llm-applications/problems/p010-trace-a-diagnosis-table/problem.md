# Trace a diagnosis table

Chapter sections 3.3 and 3.4. Six run records go through the decision list of problem p009 and are counted overall and **by kind of question**. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
from collections import Counter

def diagnose(case, retrieved_doc_ids, correct, refused):
    if not case.answerable:
        return "correct_refusal" if refused else "false_answer"
    if correct:
        return "ok"
    if case.gold_doc not in retrieved_doc_ids:
        return "retrieval"
    return "false_refusal" if refused else "generation"


class Case:
    def __init__(self, answerable, gold_doc):
        self.answerable, self.gold_doc = answerable, gold_doc


records = [
    {"id": "r1", "kind": "normal", "answerable": True, "gold_doc": "warranty", "retrieved": ["warranty", "shipping"], "correct": True, "refused": False},
    {"id": "r2", "kind": "paraphrased", "answerable": True, "gold_doc": "returns", "retrieved": ["shipping", "faq"], "correct": False, "refused": True},
    {"id": "r3", "kind": "normal", "answerable": True, "gold_doc": "returns", "retrieved": ["returns"], "correct": False, "refused": True},
    {"id": "r4", "kind": "paraphrased", "answerable": True, "gold_doc": "care", "retrieved": ["care"], "correct": False, "refused": False},
    {"id": "r5", "kind": "unanswerable", "answerable": False, "gold_doc": None, "retrieved": ["faq"], "correct": False, "refused": False},
    {"id": "r6", "kind": "unanswerable", "answerable": False, "gold_doc": None, "retrieved": ["faq"], "correct": False, "refused": True},
]

labels = []
for r in records:
    label = diagnose(Case(r["answerable"], r["gold_doc"]), r["retrieved"], r["correct"], r["refused"])
    labels.append((r["kind"], label))
overall = Counter(label for _, label in labels)
for label in sorted(overall):
    print(f"{label:<16}{overall[label]}")
for kind in ("normal", "paraphrased", "unanswerable"):
    part = Counter(label for k, label in labels if k == kind)
    print(f"{kind:<13}", dict(sorted(part.items())))
```

## Example

Record `r1` is answerable and correct, so its label is `ok` whatever was retrieved.

## After you answer

Where would you work first, according to the table, and what does the `paraphrased` row say about the retriever versus the answer step?
