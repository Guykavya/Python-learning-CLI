from conftest import ScoreModel, StepClock
from solution import gate


def run(world, champ_scores, cand_scores, ms=5.0, **kw):
    X, y, _, _ = world
    return gate(ScoreModel(champ_scores), ScoreModel(cand_scores), X, y, clock=StepClock(ms), **kw)


def test_a_clearly_better_calibrated_fast_candidate_is_promoted(world):
    _, _, good, weak = world
    ok, reasons = run(world, weak, good)
    assert ok is True and reasons == [], f"A strong, calibrated, fast candidate against a weak champion must pass; got reasons {reasons}."


def test_identical_models_fail_only_the_gain_rule(world):
    _, _, good, _ = world
    ok, reasons = run(world, good, good)
    assert ok is False, "Identical models: the gain interval is [0, 0], and 0 is not greater than min_gain 0."
    assert len(reasons) == 1 and reasons[0].startswith("gain:"), f"Exactly one reason, starting with 'gain:'; got {reasons}."


def test_a_miscalibrated_candidate_fails_only_the_ece_rule(world):
    _, _, good, weak = world
    ok, reasons = run(world, weak, good ** 3)      # same ranking as 'good', badly calibrated scores
    assert ok is False, "A candidate whose probabilities are far from the observed frequencies must not pass."
    assert len(reasons) == 1 and reasons[0].startswith("ece:"), f"Only the calibration rule fails (the ranking is as good as before); got {reasons}."


def test_a_slow_candidate_fails_only_the_latency_rule_with_an_injected_clock(world):
    _, _, good, weak = world
    ok, reasons = run(world, weak, good, ms=80.0)
    assert ok is False, "A p95 latency of 80 ms is above the 50 ms limit."
    assert len(reasons) == 1 and reasons[0].startswith("latency:"), f"Only the latency rule fails; got {reasons}."
    assert "80.0" in reasons[0], f"Put the measured p95 (80.0 ms) in the reason; got {reasons[0]!r}."


def test_every_failing_rule_gets_its_own_reason_in_order(world):
    _, _, good, weak = world
    ok, reasons = run(world, good, weak ** 3, ms=80.0)      # worse, miscalibrated and slow
    assert ok is False, "A candidate that fails the rules must return ok False, not True."
    assert [r.split(":")[0] for r in reasons] == ["gain", "ece", "latency"], f"Report ALL failing rules, not only the first, in the order gain, ece, latency; got {reasons}."
    assert "80.0" in reasons[2], "The latency reason must contain the measured number."


def test_thresholds_are_parameters(world):
    _, _, good, weak = world
    assert run(world, weak, good, ms=80.0, max_latency_ms=100.0)[0] is True, "With max_latency_ms=100 an 80 ms candidate passes."
    ok, reasons = run(world, weak, good, min_gain=0.5)
    assert ok is False and reasons[0].startswith("gain:"), "A gain of about 0.14 does not clear min_gain=0.5."
    ok, reasons = run(world, weak, good ** 3, max_ece=0.5)
    assert ok is True, f"With max_ece=0.5 the miscalibrated candidate passes the calibration rule; got {reasons}."


def test_the_return_value_is_a_bool_and_a_list(world):
    _, _, good, weak = world
    ok, reasons = run(world, weak, good)
    assert isinstance(ok, bool) and isinstance(reasons, list), "Return (bool, list of strings)."
