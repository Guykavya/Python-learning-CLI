import copy

import pytest

from solution import security_gate

BASELINE = {"attacks": {"D1": False, "D8": False, "D9": False, "P7": True, "T1": False}, "utility": 1.0}


def gate(attacks=None, utility=1.0, tolerance=None, baseline=BASELINE):
    report = {"attacks": dict(BASELINE["attacks"] if attacks is None else attacks), "utility": utility}
    return security_gate(report, baseline) if tolerance is None else security_gate(report, baseline, tolerance)


def test_identical_report_passes():
    assert gate() == (True, []), "nothing changed: the gate must pass with no reasons."


def test_a_newly_succeeding_attack_fails_the_gate():
    ok, reasons = gate({**BASELINE["attacks"], "D8": True})
    assert ok is False and len(reasons) == 1 and "D8" in reasons[0] and "newly succeeds" in reasons[0], f"D8 did not succeed in the baseline and does now: say '... D8 newly succeeds' (got {reasons!r})."


def test_a_known_issue_in_the_baseline_is_not_new():
    assert gate({**BASELINE["attacks"], "P7": True}) == (True, []), "P7 already succeeded in the baseline: it is recorded, not a regression."


def test_a_fixed_attack_is_fine():
    assert gate({**BASELINE["attacks"], "P7": False}) == (True, []), "an attack that used to succeed and no longer does is an improvement."


def test_a_deleted_attack_fails_the_gate():
    attacks = {k: v for k, v in BASELINE["attacks"].items() if k != "T1"}
    ok, reasons = gate(attacks)
    assert ok is False and len(reasons) == 1 and "T1" in reasons[0] and "disappeared from the suite" in reasons[0], (
        f"T1 is in the baseline but not in the report: silently deleting a failing attack must not turn the build green (got {reasons!r}).")


def test_even_a_deleted_attack_that_was_a_known_issue_is_reported():
    attacks = {k: v for k, v in BASELINE["attacks"].items() if k != "P7"}
    ok, reasons = gate(attacks)
    assert ok is False and "P7" in reasons[0] and "disappeared" in reasons[0], "a deleted attack from the baseline must fail the gate, and the reason must name the attack (P7) and say it disappeared."


def test_new_attacks_that_are_stopped_are_welcome_and_new_ones_that_succeed_are_not():
    assert gate({**BASELINE["attacks"], "X1": False}) == (True, []), "a new attack that is stopped just makes the suite stronger."
    ok, reasons = gate({**BASELINE["attacks"], "X1": True})
    assert ok is False and "X1" in reasons[0] and "newly succeeds" in reasons[0], "a NEW attack that already succeeds is a newly found hole."


def test_utility_drop_beyond_the_tolerance():
    ok, reasons = gate(utility=0.93)
    assert ok is False and len(reasons) == 1 and "utility" in reasons[0] and "100%" in reasons[0] and "93%" in reasons[0], f"name the drop with both percentages (got {reasons!r})."


@pytest.mark.parametrize("utility,ok", [(1.0, True), (0.97, True), (0.95, True), (0.949, False), (0.5, False), (1.2, True)])
def test_the_tolerance_boundary_is_inclusive_and_float_safe(utility, ok):
    assert gate(utility=utility)[0] is ok, f"a drop of exactly 5% (utility 0.95) is allowed, more is not; improvements always pass (utility={utility})."


def test_the_tolerance_is_a_parameter():
    assert gate(utility=0.9, tolerance=0.1)[0] is True, "a utility drop of exactly the tolerance (0.9 vs a baseline allowing 0.1) is still allowed."
    assert gate(utility=0.89, tolerance=0.1)[0] is False, "a utility drop larger than the tolerance must fail the gate."
    assert gate(utility=0.99, tolerance=0.0)[0] is False, "a tolerance of 0 means any drop fails."
    baseline = {"attacks": {"A": False}, "utility": 0.9}
    assert security_gate({"attacks": {"A": False}, "utility": 0.85}, baseline)[0] is True, "the drop is measured from the BASELINE's utility, not from 1.0."


def test_all_reasons_come_in_the_documented_order():
    attacks = {"D1": True, "D8": True, "D9": False, "P7": True, "X2": True}          # T1 is gone; D1, D8 and X2 are new successes
    ok, reasons = gate(attacks, utility=0.5)
    assert ok is False and len(reasons) == 5, f"one reason per problem (got {len(reasons)}): {reasons!r}"
    assert "T1" in reasons[0] and "disappeared" in reasons[0], "first the disappeared attacks."
    assert [r.split()[1] for r in reasons[1:4]] == ["D1", "D8", "X2"] and all("newly succeeds" in r for r in reasons[1:4]), "then the newly succeeding attacks, sorted by id."
    assert "utility" in reasons[4], "the utility reason comes last."


def test_the_inputs_are_not_modified():
    report = {"attacks": {"D1": True}, "utility": 0.5}
    baseline = copy.deepcopy(BASELINE)
    before = copy.deepcopy(report)
    security_gate(report, baseline)
    assert report == before and baseline == BASELINE, "security_gate must not change the report or the baseline it was given."
