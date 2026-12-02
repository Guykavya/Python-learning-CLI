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


def dataset_hash(cases) -> str:
    """A fingerprint of the dataset: change one character of one question and it changes."""
    payload = json.dumps([asdict(c) for c in sorted(cases, key=lambda c: c.id)], sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()[:12]

def split_dev_test(cases, test_fraction: float = 0.3, salt: str = "v1"):
    """Deterministic split by hashing the case id: the same case is always on the same side, even when cases are added."""
    dev, test = [], []
    for c in cases:
        h = int(hashlib.sha256((salt + c.id).encode()).hexdigest(), 16) % 1000 / 1000
        (test if h < test_fraction else dev).append(c)
    return dev, test
