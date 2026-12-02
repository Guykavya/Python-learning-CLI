import json

import pytest

from conftest import DOCS, KD, EvalCase, factory, kestrel_cases, save_jsonl
from solution import main


@pytest.fixture(scope="module")
def workdir(tmp_path_factory):
    d = tmp_path_factory.mktemp("suite")
    save_jsonl(kestrel_cases(KD), d / "cases.jsonl")
    other = kestrel_cases(KD)[:20] + [EvalCase("x1", "Is there a Berlin shop?", False, None, None, ("unanswerable",))]
    save_jsonl(other, d / "other.jsonl")
    return d


def run(workdir, capsys, *args):
    code = main([str(a) for a in args], factory, DOCS)
    return code, capsys.readouterr().out


@pytest.fixture(scope="module")
def baseline(workdir):
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = main(["baseline", "--dataset", str(workdir / "cases.jsonl"), "--out", str(workdir / "base.json"), "--label", "base"], factory, DOCS)
    return code, buf.getvalue()


def test_baseline_writes_a_run_and_prints_one_line(baseline, workdir):
    code, out = baseline
    assert code == 0 and (workdir / "base.json").exists(), "The baseline command must exit with 0 and write the run file given by --out."
    assert out.startswith("base: 44 cases, dataset ") and "| ok 0.61, retrieval_hit 0.81, false_answer 0.25, wrong_refusal 0.36" in out, out
    saved = json.loads((workdir / "base.json").read_text())
    assert saved["label"] == "base" and saved["n"] == 44, "The saved run must carry the --label and the number of cases."


def test_an_unchanged_system_passes(baseline, workdir, capsys):
    code, out = run(workdir, capsys, "check", "--dataset", workdir / "cases.jsonl", "--baseline", workdir / "base.json")
    assert code == 0 and out.rstrip().endswith("GATE: passed") and "FAIL" not in out, out
    assert out.startswith("candidate: 44 cases | ok 0.61"), "The check output must start with the candidate summary line: 'candidate: <n> cases | ok ...'."


def test_over_refusing_is_blocked_with_a_reason_that_names_the_metric(baseline, workdir, capsys):
    code, out = run(workdir, capsys, "check", "--dataset", workdir / "cases.jsonl", "--baseline", workdir / "base.json", "--config", '{"min_coverage": 0.6}')
    assert code == 1 and "GATE: BLOCKED" in out, "A candidate that over-refuses must exit with 1 and print 'GATE: BLOCKED'."
    assert any(line.startswith("FAIL: wrong_refusal got significantly worse") for line in out.splitlines()), out


def test_an_accepted_trade_off_passes_and_is_still_visible(baseline, workdir, capsys):
    code, out = run(workdir, capsys, "check", "--dataset", workdir / "cases.jsonl", "--baseline", workdir / "base.json",
                    "--config", '{"min_coverage": 0.6}', "--accept", "ok,wrong_refusal")
    assert code == 0 and out.rstrip().endswith("GATE: passed"), out
    assert any(l.startswith("ACCEPTED: wrong_refusal") for l in out.splitlines()) and any(l.startswith("ACCEPTED: ok ") for l in out.splitlines()), "accepted failures are printed, not hidden."
    assert "FAIL:" not in out, "Accepted metrics must not also be printed as FAIL lines."


def test_a_retrieval_regression_trips_the_hard_limit(baseline, workdir, capsys):
    code, out = run(workdir, capsys, "check", "--dataset", workdir / "cases.jsonl", "--baseline", workdir / "base.json", "--config", '{"top_k": 1}')
    assert code == 1 and "FAIL: retrieval_hit = 0.72 violates the hard limit >= 0.8" in out, out


def test_a_different_dataset_is_refused(baseline, workdir, capsys):
    code, out = run(workdir, capsys, "check", "--dataset", workdir / "other.jsonl", "--baseline", workdir / "base.json")
    assert code == 1 and "different datasets" in out and out.rstrip().endswith("GATE: BLOCKED"), "numbers from different questions are not comparable."
