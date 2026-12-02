import types

import pytest

from conftest import DOCS, HARD_QUESTIONS, QUESTIONS, Config, RagSystem
from solution import EvalCase, dataset_hash, load_run, run_eval, save_run, summarize, values

KD = types.SimpleNamespace(QUESTIONS=QUESTIONS, HARD_QUESTIONS=HARD_QUESTIONS)


def cases():
    normal = [EvalCase(f"n{i:02d}", q, True, d, p, ("normal",)) for i, (q, d, p) in enumerate([x for x in QUESTIONS if x[1]], 1)][:5]
    para = [EvalCase(f"p{i:02d}", q, True, d, p, ("paraphrased",)) for i, (q, d, p) in enumerate(HARD_QUESTIONS, 1)][:2]
    unans = [EvalCase(f"u{i:02d}", q, False, None, None, ("unanswerable", "off-library")) for i, (q, d, p) in enumerate([x for x in QUESTIONS if not x[1]], 1)][:3]
    return normal + para + unans


@pytest.fixture(scope="module")
def run():
    return run_eval(RagSystem(DOCS, Config()), cases(), DOCS, "base")


def test_the_run_record(run):
    assert run["label"] == "base" and run["n"] == 10 and len(run["cases"]) == 10, "The run record needs the label, the case count n and one row per case."
    assert run["dataset_hash"] == dataset_hash(cases()) and run["config"]["top_k"] == 3 and run["config"]["retriever"] == "bm25+lsa", "the configuration travels with the run."
    row = run["cases"][0]
    assert set(row) == {"id", "tags", "answerable", "answer", "refused", "retrieved", "scores"} and row["tags"] == ["normal"] and row["id"] == "n01", "Each case row must have exactly the keys id, tags, answerable, answer, refused, retrieved and scores, with tags as a list."
    assert "30 days" in row["answer"] and row["scores"]["correct"] == 1 and row["scores"]["retrieval_hit"] == 1, "the first normal question is answered correctly."
    assert run["cases"][-1]["answerable"] is False and run["cases"][-1]["scores"]["retrieval_hit"] is None, "retrieval does not apply to an unanswerable case."


def test_values_skip_metrics_that_do_not_apply(run):
    hit = values(run, "retrieval_hit")
    assert len(hit) == 7 and "u01" not in hit, "only the 7 answerable cases have a retrieval score."
    assert set(values(run, "retrieval_hit", "paraphrased")) == {"p01", "p02"} and len(values(run, "false_answer")) == 3, "values must only include cases where the metric applies, filtered by the tag when one is given; false_answer applies to the 3 unanswerable cases."
    assert values(run, "ok", "no-such-tag") == {}, "A tag that no case has must give an empty dict."


def test_summary_with_intervals_and_slices(run):
    s = summarize(run)
    assert s["ok"]["n"] == 10 and 0.0 <= s["ok"]["ci"][0] <= s["ok"]["mean"] <= s["ok"]["ci"][1] <= 1.0, "summarize must give each metric its n, its mean and a [low, high] confidence interval that contains the mean."
    assert s["retrieval_hit"]["n"] == 7 and s["false_answer"]["n"] == 3 and "ci" not in s["latency_ms"], "binary metrics get a Wilson interval; latency does not."
    para = summarize(run, "paraphrased")
    assert para["ok"]["n"] == 2 and "false_answer" not in para, "metrics with no values in the slice are left out."
    assert summarize(run, "normal")["ok"]["mean"] > summarize(run, "paraphrased")["ok"]["mean"], "paraphrased questions are harder for this system."
    expected = sum(r["scores"]["ok"] for r in run["cases"]) / 10
    assert s["ok"]["mean"] == pytest.approx(expected), "The mean of ok must be the plain average of the per-case ok scores."


def test_save_and_load_round_trip(run, tmp_path):
    path = tmp_path / "run.json"
    save_run(run, path)
    assert load_run(path) == run, "a run must survive the JSON round trip unchanged."
    assert load_run(str(path))["dataset_hash"] == run["dataset_hash"], "load_run must accept a str path as well as a Path."


def test_a_second_run_gives_the_same_answers(run):
    again = run_eval(RagSystem(DOCS, Config()), cases(), DOCS, "again")
    strip = lambda r: [(x["id"], x["answer"], x["refused"], x["retrieved"], x["scores"]["ok"]) for x in r["cases"]]
    assert strip(again) == strip(run) and again["dataset_hash"] == run["dataset_hash"], "an evaluation that changes between identical runs cannot see real changes."
    other = run_eval(RagSystem(DOCS, Config(min_coverage=0.8)), cases(), DOCS, "strict")
    assert other["config"]["min_coverage"] == 0.8 and other["dataset_hash"] == run["dataset_hash"], "The config must be stored as run (min_coverage 0.8) and the dataset hash must stay the same for the same cases."
