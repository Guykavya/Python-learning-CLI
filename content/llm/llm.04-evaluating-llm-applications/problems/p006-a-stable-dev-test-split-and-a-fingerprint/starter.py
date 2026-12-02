import hashlib
import json
from dataclasses import asdict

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


def split_dev_test(cases, test_fraction=0.3, salt="v1"):
    half = int(len(cases) * (1 - test_fraction))
    return list(cases[:half]), list(cases[half:])


def dataset_hash(cases):
    return str(len(cases))
