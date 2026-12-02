"""Given code (chapter sections 2 to 8): dataset loading, answer metrics, statistics, run_eval, summarize, compare_runs and gate.
Write main(argv, factory, docs) at the bottom."""
import argparse
import hashlib
import json
import math
import re
import statistics
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field

import numpy as np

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


def load_jsonl(path) -> list[EvalCase]:
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                row["tags"] = tuple(row.get("tags", ()))
                out.append(EvalCase(**row))
    return out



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


def bootstrap_ci(values, n_boot: int = 2000, seed: int = 0, level: float = 0.95) -> tuple[float, float]:
    """Resample the per-question scores with replacement; the spread of the means is the uncertainty."""
    v = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    means = v[rng.integers(0, len(v), size=(n_boot, len(v)))].mean(axis=1)
    lo = (1 - level) / 2
    return float(np.quantile(means, lo)), float(np.quantile(means, 1 - lo))


def paired_difference(new, base, n_boot: int = 4000, seed: int = 0) -> dict:
    """Per-question differences between two systems on the SAME questions. Returns the mean difference, its 95% interval,
    and a verdict: 'better', 'worse' or 'unclear' (the interval contains 0)."""
    d = np.asarray(new, dtype=float) - np.asarray(base, dtype=float)
    lo, hi = bootstrap_ci(d, n_boot, seed)
    verdict = "better" if lo > 0 else "worse" if hi < 0 else "unclear"
    return {"mean_diff": float(d.mean()), "ci_low": lo, "ci_high": hi, "verdict": verdict,
            "improved": int((d > 0).sum()), "worsened": int((d < 0).sum()), "n": int(len(d))}


def sign_test_p(improved: int, worsened: int) -> float:
    """Exact two-sided sign test (McNemar's exact test for yes/no scores): among the questions that CHANGED,
    is the split between better and worse more lopsided than chance?"""
    n = improved + worsened
    if n == 0:
        return 1.0
    k = min(improved, worsened)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)



BINARY = ("retrieval_hit", "correct", "wrong_refusal", "false_answer", "ok", "cite_ok")
HEADLINE = ("ok", "retrieval_hit", "correct", "false_answer", "wrong_refusal")


def run_eval(system, cases, docs, label: str = "run") -> dict:
    chunk_text = {c.id: c.text for c in system.chunks}
    doc_text = {d["id"]: " ".join(t for _, t in d["sections"]) for d in docs}
    rows = []
    for case in cases:
        result = system.answer(case.question)
        rows.append({"id": case.id, "tags": list(case.tags), "answerable": case.answerable, "answer": result.answer, "refused": result.refused,
                     "retrieved": result.retrieved, "scores": score_case(case, result, chunk_text, doc_text)})
    return {"label": label, "config": asdict(system.cfg), "dataset_hash": dataset_hash(cases), "n": len(rows), "cases": rows}


def values(run: dict, metric: str, tag: str | None = None) -> dict:
    """{case id: score} for the cases where the metric applies."""
    return {r["id"]: r["scores"][metric] for r in run["cases"] if r["scores"].get(metric) is not None and (tag is None or tag in r["tags"])}


def summarize(run: dict, tag: str | None = None) -> dict:
    out = {}
    for m in BINARY + ("rr", "token_f1", "support", "latency_ms", "prompt_tokens"):
        v = list(values(run, m, tag).values())
        if not v:
            continue
        entry = {"n": len(v), "mean": sum(v) / len(v)}
        if m in BINARY:
            entry["ci"] = wilson_interval(int(sum(v)), len(v))
        out[m] = entry
    return out


LOWER_IS_BETTER = {"false_answer", "wrong_refusal", "latency_ms", "prompt_tokens"}


def compare_runs(base: dict, new: dict, metric: str = "ok", tag: str | None = None, alpha: float = 0.05) -> dict:
    """Paired comparison on the cases both runs share. `improved` and `worsened` count cases that moved in the GOOD and the BAD
    direction (for 'false_answer' a drop is good). Verdict: 'better', 'worse' or 'unclear'. Yes/no metrics use the exact sign test
    on the cases that changed; other metrics use a bootstrap interval. `diff` is always new minus base."""
    if base["dataset_hash"] != new["dataset_hash"]:
        raise ValueError("the two runs used different datasets: their numbers are not comparable")
    b, n = values(base, metric, tag), values(new, metric, tag)
    ids = sorted(set(b) & set(n))
    sign = -1.0 if metric in LOWER_IS_BETTER else 1.0
    benefit_new, benefit_base = [sign * n[i] for i in ids], [sign * b[i] for i in ids]
    d = paired_difference(benefit_new, benefit_base)
    out = {"n": d["n"], "diff": sign * d["mean_diff"], "improved": d["improved"], "worsened": d["worsened"],
           "ci_low": min(sign * d["ci_low"], sign * d["ci_high"]), "ci_high": max(sign * d["ci_low"], sign * d["ci_high"]),
           "p_sign": sign_test_p(d["improved"], d["worsened"]), "flipped": [i for i in ids if n[i] != b[i]]}
    if metric in BINARY:
        out["verdict"] = "unclear" if out["p_sign"] > alpha else ("better" if d["improved"] > d["worsened"] else "worse")
    else:
        out["verdict"] = d["verdict"]
    return out


DEFAULT_RULES = {"hard": {"false_answer": ("<=", 0.60), "retrieval_hit": (">=", 0.80), "ok": (">=", 0.50)},
                 "track": ["ok", "retrieval_hit", "false_answer", "wrong_refusal"], "warn_drop": 0.03}


def gate(base: dict, new: dict, rules: dict = DEFAULT_RULES) -> dict:
    """Decide whether a change may merge. FAIL on a broken hard threshold or on a tracked metric that got significantly WORSE;
    WARN on a drop that is too small to be sure about."""
    failures, warnings = [], []
    summary = summarize(new)
    for metric, (op, limit) in rules["hard"].items():
        mean = summary[metric]["mean"]
        if (op == "<=" and mean > limit) or (op == ">=" and mean < limit):
            failures.append(f"{metric} = {mean:.2f} violates the hard limit {op} {limit}")
    for metric in rules["track"]:
        d = compare_runs(base, new, metric)
        if d["verdict"] == "worse":
            failures.append(f"{metric} got significantly worse: {d['diff']:+.3f} (95% interval {d['ci_low']:+.3f} to {d['ci_high']:+.3f}; "
                            f"{d['worsened']} cases worse, {d['improved']} better; sign test p = {d['p_sign']:.3f})")
        elif d["worsened"] > d["improved"] and abs(d["diff"]) >= rules["warn_drop"]:
            warnings.append(f"{metric} moved {d['diff']:+.3f} the wrong way ({d['worsened']} worse, {d['improved']} better), but that is not provable with {d['n']} cases (p = {d['p_sign']:.2f})")
    return {"passed": not failures, "failures": failures, "warnings": warnings}


def save_run(run: dict, path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(run, f, indent=1)


def load_run(path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)



def main(argv, factory, docs):
    ap = argparse.ArgumentParser(prog="evalsuite")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("baseline")
    b.add_argument("--dataset", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--config", default="{}")
    b.add_argument("--label", default="baseline")
    c = sub.add_parser("check")
    c.add_argument("--dataset", required=True)
    c.add_argument("--baseline", required=True)
    c.add_argument("--config", default="{}")
    c.add_argument("--accept", default="", help="comma-separated metrics whose failures are accepted trade-offs")
    args = ap.parse_args(argv)
    cases = load_jsonl(args.dataset)
    run = run_eval(factory(json.loads(args.config)), cases, docs, getattr(args, "label", "candidate"))
    s = summarize(run)
    line = ", ".join(f"{m} {s[m]['mean']:.2f}" for m in ("ok", "retrieval_hit", "false_answer", "wrong_refusal") if m in s)
    if args.cmd == "baseline":
        save_run(run, args.out)
        print(f"{run['label']}: {run['n']} cases, dataset {run['dataset_hash']} | {line}")
        return 0
    base = load_run(args.baseline)
    print(f"candidate: {run['n']} cases | {line}")
    try:
        result = gate(base, run)
    except ValueError as exc:
        print("FAIL:", exc)
        print("GATE: BLOCKED")
        return 1
    accepted = {m.strip() for m in args.accept.split(",") if m.strip()}
    failures = []
    for f in result["failures"]:
        if f.split(" ")[0] in accepted:
            print("ACCEPTED:", f)
        else:
            failures.append(f)
    for f in failures:
        print("FAIL:", f)
    for w in result["warnings"]:
        print("WARN:", w)
    print("GATE:", "passed" if not failures else "BLOCKED")
    return 0 if not failures else 1
