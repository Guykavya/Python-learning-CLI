import math

import pytest

from solution import cosine, step_decay, warmup_cosine


def test_step_decay_boundaries():
    assert step_decay(0) == pytest.approx(0.1), "step_decay(0) must be lr0 = 0.1."
    assert step_decay(29) == pytest.approx(0.1), "step_decay(29) is still 0.1: the first drop happens at t = 30 (t // every)."
    assert step_decay(30) == pytest.approx(0.05), "step_decay(30) must be 0.05: lr0 * drop ** (30 // 30)."
    assert step_decay(90) == pytest.approx(0.0125), "step_decay(90) = 0.1 * 0.5**3 = 0.0125: use integer division t // every."
    assert step_decay(45, lr0=1.0, drop=0.1, every=20) == pytest.approx(0.01), (
        "with lr0=1, drop=0.1, every=20, t=45 gives 1 * 0.1**2 = 0.01: use the arguments, not the defaults.")


def test_cosine_end_points_and_middle():
    assert cosine(0) == pytest.approx(0.1), "cosine(0) must be lr0."
    assert cosine(50) == pytest.approx(0.05), "at t = T/2 the cosine is halfway between lr0 and lr_min: 0.05."
    assert cosine(100) == pytest.approx(0.0, abs=1e-15), "cosine(T) must reach lr_min = 0: did you use cos(pi * t / T)?"
    assert cosine(0, T=40, lr0=0.5, lr_min=0.1) == pytest.approx(0.5), "cosine(0) is lr0 whatever lr_min is."
    assert cosine(40, T=40, lr0=0.5, lr_min=0.1) == pytest.approx(0.1), "cosine(T) must equal lr_min, here 0.1."
    assert cosine(20, T=40, lr0=0.5, lr_min=0.1) == pytest.approx(0.3), (
        "halfway, the rate is (lr0 + lr_min) / 2 = 0.3: is lr_min added outside, and only (lr0 - lr_min) scaled?")


def test_chapter_table():
    table = {0: (0.1, 0.1, 0.01), 5: (0.1, 0.0994, 0.06), 20: (0.1, 0.0905, 0.097),
             30: (0.05, 0.0794, 0.0883), 70: (0.025, 0.0206, 0.025), 99: (0.0125, 0.0, 0.0)}
    for t, (sd, cs, wc) in table.items():
        assert round(step_decay(t), 4) == sd, f"step_decay({t}) should round to {sd} (chapter 5.5 table)."
        assert round(cosine(t), 4) == cs, f"cosine({t}) should round to {cs} (chapter 5.5 table)."
        assert round(warmup_cosine(t), 4) == wc, f"warmup_cosine({t}) should round to {wc} (chapter 5.5 table)."


@pytest.mark.parametrize("T, warm, lr0", [(100, 10, 0.1), (50, 5, 3e-4), (20, 1, 1.0)])
def test_warmup_key_points(T, warm, lr0):
    assert warmup_cosine(0, T, warm, lr0) == pytest.approx(lr0 / warm), (
        "step 0 of the warm-up is lr0 / warm, not 0: the formula is lr0 * (t + 1) / warm.")
    assert warmup_cosine(warm - 1, T, warm, lr0) == pytest.approx(lr0), "the last warm-up step (t = warm - 1) must reach lr0."
    assert warmup_cosine(warm, T, warm, lr0) == pytest.approx(lr0), (
        "the first step after warm-up starts the cosine at lr0: call cosine(t - warm, T - warm, lr0).")
    assert warmup_cosine(T, T, warm, lr0) == pytest.approx(0.0, abs=1e-15), (
        "at t = T the rate must be 0: the cosine runs over T - warm steps, not over T.")


def test_warmup_rises_then_never_rises():
    T, warm = 100, 10
    vals = [warmup_cosine(t, T, warm) for t in range(T + 1)]
    assert all(a < b for a, b in zip(vals[:warm - 1], vals[1:warm])), "during the warm-up the rate must rise every step."
    after = vals[warm:]
    assert all(b <= a + 1e-15 for a, b in zip(after, after[1:])), "after the warm-up the rate must never rise again."


def test_returns_floats():
    for v in (step_decay(3), cosine(3), warmup_cosine(3), warmup_cosine(30)):
        assert isinstance(v, float), f"return a Python float, got {type(v).__name__}."
    assert math.isfinite(cosine(7, T=7)), "cosine at t = T must be a finite number."
