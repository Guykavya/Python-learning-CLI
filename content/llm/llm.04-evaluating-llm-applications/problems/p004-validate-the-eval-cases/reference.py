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


def validate_cases(cases, docs):
    problems, seen = [], set()
    text_of = {d["id"]: " ".join(t for _, t in d["sections"]).lower() for d in docs}
    for c in cases:
        if c.id in seen:
            problems.append(f"{c.id}: duplicate id")
        seen.add(c.id)
        if not c.question.strip():
            problems.append(f"{c.id}: the question is empty")
        elif not c.question.strip().endswith("?"):
            problems.append(f"{c.id}: the question does not end with '?'")
        if c.answerable:
            if not c.gold_doc or not c.gold_phrase:
                problems.append(f"{c.id}: an answerable case needs gold_doc and gold_phrase")
            elif c.gold_doc not in text_of:
                problems.append(f"{c.id}: gold document {c.gold_doc!r} does not exist")
            elif c.gold_phrase.lower() not in text_of[c.gold_doc]:
                problems.append(f"{c.id}: the gold phrase {c.gold_phrase!r} is not in {c.gold_doc}")
        elif c.gold_doc or c.gold_phrase:
            problems.append(f"{c.id}: an unanswerable case must not have a gold answer")
    return problems
