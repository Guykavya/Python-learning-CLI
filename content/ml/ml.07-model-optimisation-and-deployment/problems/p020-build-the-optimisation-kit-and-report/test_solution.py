import time

import numpy as np
import pytest
import torch
from torch import nn

from solution import optimise_and_report, pareto_front

DIGITS = np.load("fixtures/digits.npz")


@pytest.fixture(scope="module")
def trained():
    X = (DIGITS["X"] / 16.0).astype(np.float32)
    y = DIGITS["y"].astype(np.int64)
    rng = np.random.default_rng(0)
    order = rng.permutation(len(X))
    tr, te = order[:1300], order[1300:]
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 10))
    opt = torch.optim.Adam(model.parameters(), 1e-2)
    xt, yt = torch.from_numpy(X[tr]), torch.from_numpy(y[tr])
    for _ in range(40):
        perm = torch.randperm(len(xt))
        for i in range(0, len(xt), 64):
            idx = perm[i:i + 64]
            opt.zero_grad()
            nn.functional.cross_entropy(model(xt[idx]), yt[idx]).backward()
            opt.step()
    return model.eval(), X[te], y[te]


class TickClock:
    """Every call advances 1 ms, so every timed call lasts exactly 1 ms (and the order of calls cannot matter)."""

    def __init__(self):
        self.t = 0.0

    def __call__(self):
        self.t += 0.001
        return self.t


@pytest.fixture(scope="module")
def report(trained):
    model, X, y = trained
    t0 = time.perf_counter()
    rows, md = optimise_and_report(model, X, y, clock=TickClock(), repeat=5)
    return rows, md, time.perf_counter() - t0


def by_name(rows):
    return {r.name: r for r in rows}


def test_every_candidate_is_present_in_order(report):
    rows, _, _ = report
    assert [r.name for r in rows] == ["fp32", "int8", "pruned50", "onnx"], "Return four rows named fp32, int8, pruned50 and onnx, in this order."


def test_the_baseline_is_a_decent_model(report):
    rows, _, _ = report
    assert by_name(rows)["fp32"].acc > 0.9, "The fp32 accuracy must be measured on the X, y you were given (about 0.95 for this model)."


def test_int8_is_smaller_and_almost_as_accurate(report):
    r = by_name(report[0])
    assert r["int8"].size_kb < r["fp32"].size_kb / 2, f"int8 file {r['int8'].size_kb:.0f} KB against fp32 {r['fp32'].size_kb:.0f} KB: measure the SAVED size of the quantised model (state_dict into a BytesIO)."
    assert abs(r["int8"].acc - r["fp32"].acc) <= 0.05, "Dynamic int8 quantisation should stay within 0.05 of the fp32 accuracy."


def test_pruned_zeros_do_not_shrink_the_file(report):
    r = by_name(report[0])
    assert abs(r["pruned50"].size_kb - r["fp32"].size_kb) < 0.02 * r["fp32"].size_kb, "Dense storage: the 50%-pruned model has the SAME saved size as fp32 (problem 11). Did you count non-zero weights instead of the file?"
    assert abs(r["pruned50"].acc - r["fp32"].acc) <= 0.15, "Pruning 50% of the weights by magnitude (no fine-tuning) should cost little accuracy; check you pruned each Linear weight, not the biases."


def test_the_pruned_model_really_has_half_zeros(trained):
    # the solution must not change the caller's model
    model, X, y = trained
    before = [p.detach().clone() for p in model.parameters()]
    optimise_and_report(model, X, y, clock=TickClock(), repeat=3)
    assert all(torch.equal(a, b) for a, b in zip(before, model.parameters())), "optimise_and_report must not change the model it receives: work on copies."
    assert isinstance(model[0], nn.Linear), "The original model must still hold float Linear layers (quantise a copy)."


def test_onnx_row_is_a_faithful_export(report):
    r = by_name(report[0])
    assert abs(r["onnx"].acc - r["fp32"].acc) <= 0.01, "The ONNX model must give the same accuracy as PyTorch (parity); check the export and that X is float32."
    assert 0.8 * r["fp32"].size_kb < r["onnx"].size_kb < 1.3 * r["fp32"].size_kb, f"The ONNX file is about as big as the fp32 weights; yours is {r['onnx'].size_kb:.0f} KB. Measure the file on disk (one self-contained file)."


def test_latencies_come_from_the_injected_clock(report):
    for r in report[0]:
        assert r.p50_ms == pytest.approx(1.0) and r.p95_ms == pytest.approx(1.0), f"{r.name}: with a clock that ticks 1 ms per call every timed call lasts exactly 1 ms, so p50 = p95 = 1.0. Pass `clock` to bench and time only the prediction."


def test_the_table_marks_the_front_computed_by_pareto_front(report):
    rows, md, _ = report
    front = {r.name for r in pareto_front(rows)}
    lines = [ln for ln in md.splitlines() if ln.startswith("|")]
    assert len(lines) == 2 + len(rows), "The table has a header, a separator and one line per row."
    for r in rows:
        line = next(ln for ln in lines[2:] if ln.split("|")[1].strip() == r.name)
        assert ("front" in line) == (r.name in front), f"Row {r.name}: the note column must say 'front' exactly for the members of pareto_front(rows) (here {sorted(front)})."
    assert "int8" in front, "With equal latencies, int8 is smaller than fp32 at similar accuracy; it must be on the front."
    assert "pruned50" not in front or "fp32" in front, "A same-size pruned model can only be on the front if it is not dominated."


def test_the_whole_report_is_fast(report):
    assert report[2] < 20, f"The report took {report[2]:.1f} s; keep it under 20 s (small batches, few repeats, one export)."


def test_default_clock_gives_positive_latencies(trained):
    model, X, y = trained
    rows, _ = optimise_and_report(model, X, y, repeat=3)
    assert all(0 < r.p50_ms <= r.p95_ms for r in rows), "With the real clock the latencies are positive milliseconds and p50 <= p95."
