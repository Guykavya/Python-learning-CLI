import pytest

from solution import gate

BASE = {"dataset_hash": "abc", "metrics": {"ok": 0.60, "retrieval_hit": 0.90, "false_answer_rate": 0.30, "latency_ms": 120.0}}
RULES = {"max_drop": {"ok": 0.03, "retrieval_hit": 0.05}, "min_level": {"retrieval_hit": 0.80}, "max_value": {"false_answer_rate": 0.40, "latency_ms": 200.0}}


def new_run(**metrics):
    return {"dataset_hash": "abc", "metrics": {**BASE["metrics"], **metrics}}


def test_an_unchanged_run_passes():
    assert gate(BASE, new_run(), RULES) == {"passed": True, "failures": [], "warnings": []}, "A run identical to the baseline must pass with no failures and no warnings."


def test_a_drop_beyond_the_allowance_fails_with_a_readable_reason():
    out = gate(BASE, new_run(ok=0.55), RULES)
    assert out["passed"] is False and out["failures"] == ["ok dropped by 0.050 (limit 0.030): 0.600 -> 0.550"], out
    assert gate(BASE, new_run(ok=0.57), RULES)["passed"] is True, "a drop of exactly the allowed 0.03 is fine (tolerance for floating point)."
    assert gate(BASE, new_run(ok=0.70), RULES)["passed"] is True, "an improvement never fails a max_drop rule."


def test_levels_and_ceilings():
    out = gate(BASE, new_run(retrieval_hit=0.78, latency_ms=250.0, false_answer_rate=0.45), RULES)
    assert out["failures"] == ["retrieval_hit dropped by 0.120 (limit 0.050): 0.900 -> 0.780",
                               "retrieval_hit = 0.780 is below the minimum 0.800",
                               "false_answer_rate = 0.450 is above the ceiling 0.400",
                               "latency_ms = 250.000 is above the ceiling 200.000"], "check max_drop, then min_level, then max_value, each in the rule order."


def test_an_accepted_trade_off_becomes_a_warning():
    rules = {**RULES, "accepted": ["ok"]}
    out = gate(BASE, new_run(ok=0.50, latency_ms=250.0), rules)
    assert out["passed"] is False and out["failures"] == ["latency_ms = 250.000 is above the ceiling 200.000"], "An accepted metric must not fail the gate, but another failing metric (latency_ms above its ceiling) still must."
    assert out["warnings"] == ["accepted trade-off: ok dropped by 0.100 (limit 0.030): 0.600 -> 0.500"], "An accepted drop is reported as a warning with the text 'accepted trade-off: ' in front of the normal message."
    assert gate(BASE, new_run(ok=0.50), rules) == {"passed": True, "failures": [], "warnings": ["accepted trade-off: ok dropped by 0.100 (limit 0.030): 0.600 -> 0.500"]}, "When the only problem is an accepted trade-off, the gate must pass and keep the warning."


def test_different_datasets_are_refused_and_missing_metrics_named():
    with pytest.raises(ValueError, match="different datasets"):
        gate(BASE, {"dataset_hash": "xyz", "metrics": BASE["metrics"]}, RULES)
    with pytest.raises(ValueError, match="latency_ms"):
        gate(BASE, {"dataset_hash": "abc", "metrics": {"ok": 0.6, "retrieval_hit": 0.9, "false_answer_rate": 0.3}}, RULES)
    assert gate(BASE, new_run(), {}) == {"passed": True, "failures": [], "warnings": []}, "With no rules nothing can fail: the gate must pass with empty failures and warnings."
