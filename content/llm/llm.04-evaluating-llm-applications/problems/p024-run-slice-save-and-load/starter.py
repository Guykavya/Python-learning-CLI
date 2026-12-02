"""Given code (chapter sections 2 to 4): EvalCase, dataset_hash, the answer metrics, score_case, wilson_interval. Write run_eval, values, summarize, save_run and load_run below."""
import hashlib
import json
import math
import re
from collections import Counter
from dataclasses import asdict, dataclass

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


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())


def normalise(text: str) -> str:
    return " ".join(words(text))


def exact_match(pred: str, gold: str) -> bool:
    return normalise(pred) == normalise(gold)


def contains_phrase(pred: str, phrase: str) -> bool:
    return normalise(phrase) in normalise(pred)


def token_f1(pred: str, gold: str) -> float:
    """Overlap of words between the answer and a reference: F1 of precision and recall over word counts."""
    p, g = Counter(words(pred)), Counter(words(gold))
    common = sum((p & g).values())
    if not p or not g or common == 0:
        return 0.0
    precision, recall = common / sum(p.values()), common / sum(g.values())
    return 2 * precision * recall / (precision + recall)


def rouge1_recall(pred: str, ref: str) -> float:
    """What share of the reference's words does the answer contain? (ROUGE-1 recall.)"""
    r, p = Counter(words(ref)), Counter(words(pred))
    return sum((r & p).values()) / sum(r.values()) if r else 0.0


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


def gold_sentence(doc_text: str, phrase: str) -> str:
    for s in re.split(r"(?<=[.!?])\s+", doc_text):
        if phrase.lower() in s.lower():
            return s.strip()
    return ""


def score_case(case, result, chunk_text: dict, doc_text: dict) -> dict:
    """Scores for one case. Metrics that do not apply (retrieval on an unanswerable question) are None."""
    s = {"latency_ms": result.latency_ms, "prompt_tokens": result.prompt_tokens}
    if not case.answerable:
        s.update(retrieval_hit=None, rr=None, correct=None, wrong_refusal=None, token_f1=None, support=None, cite_ok=None,
                 false_answer=0 if result.refused else 1, ok=1 if result.refused else 0)
        return s
    rel = [i for i, cid in enumerate(result.retrieved) if cid.split(":")[0] == case.gold_doc and case.gold_phrase.lower() in chunk_text[cid].lower()]
    cited_text = [chunk_text[c] for c in result.cited]
    correct = (not result.refused) and contains_phrase(result.answer, case.gold_phrase)
    cite_ok = bool(result.cited) and all(case.gold_phrase.lower() in chunk_text[c].lower() for c in result.cited)
    ref = gold_sentence(doc_text[case.gold_doc], case.gold_phrase)
    s.update(retrieval_hit=1 if rel else 0, rr=1 / (rel[0] + 1) if rel else 0.0, correct=1 if correct else 0,
             wrong_refusal=1 if result.refused else 0, token_f1=0.0 if result.refused else token_f1(result.answer, ref),
             support=None if result.refused else support_score(result.answer, cited_text), cite_ok=1 if cite_ok else 0,
             false_answer=None, ok=1 if correct else 0)
    return s


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% interval for a proportion. Better than mean +/- 2 standard errors when n is small or p is near 0 or 1."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


BINARY = ("retrieval_hit", "correct", "wrong_refusal", "false_answer", "ok", "cite_ok")


def run_eval(system, cases, docs, label="run"):
    return {"label": label, "config": {}, "dataset_hash": dataset_hash(cases), "n": 0, "cases": []}


def values(run, metric, tag=None):
    return {}


def summarize(run, tag=None):
    return {}


def save_run(run, path):
    pass


def load_run(path):
    return {}
