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
