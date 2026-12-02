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


def near_duplicates(cases, threshold=0.8):
    return []


def drop_duplicates_of(hand, synthetic):
    return list(synthetic), []
