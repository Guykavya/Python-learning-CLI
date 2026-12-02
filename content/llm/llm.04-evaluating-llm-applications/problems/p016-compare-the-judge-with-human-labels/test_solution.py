import pytest

from solution import agreement_report


def test_hand_checked():
    human = [True, True, True, True, True, True, False, False, False, False]
    judge = [True, True, True, True, True, False, False, False, False, True]
    r = agreement_report(human, judge)
    assert r["n"] == 10 and r["n_used"] == 10 and r["abstain_rate"] == 0.0, "n counts all pairs, n_used the pairs where the judge answered, abstain_rate the share of None answers."
    assert r["agreement"] == pytest.approx(0.8) and r["kappa"] == pytest.approx(0.28 / 0.48), "agreement is the share of used pairs that match; kappa corrects it for chance."
    assert r["false_pass"] == 1 and r["false_fail"] == 1, "false_pass counts judge True where the human said False; false_fail the opposite. Check which is which."


def test_abstentions_are_reported_but_not_scored():
    human = [True, False, True, False, True]
    judge = [True, None, True, None, False]
    r = agreement_report(human, judge)
    assert r["n"] == 5 and r["n_used"] == 3 and r["abstain_rate"] == pytest.approx(0.4), "Judge answers of None are abstentions: count them in n and abstain_rate, but leave them out of n_used and the scores."
    assert r["agreement"] == pytest.approx(2 / 3), "only the three pairs where the judge answered count."
    assert r["false_fail"] == 1 and r["false_pass"] == 0, "Count false_fail and false_pass over the used pairs only (judge False for a human True is a false fail)."


def test_a_judge_that_passes_everything_is_exposed_by_kappa_and_false_passes():
    human = [True] * 6 + [False] * 4
    r = agreement_report(human, [True] * 10)
    assert r["agreement"] == pytest.approx(0.6) and r["kappa"] == pytest.approx(0.0), "agreement 60% looks fine; kappa 0 shows the judge says nothing."
    assert r["false_pass"] == 4, "A judge that passes everything must show every human-False case as a false pass."


def test_nothing_usable_and_validation():
    r = agreement_report([True, False], [None, None])
    assert r["agreement"] is None and r["kappa"] is None and r["abstain_rate"] == 1.0 and r["n_used"] == 0, "When the judge never answered, agreement and kappa must be None, abstain_rate 1.0 and n_used 0."
    assert agreement_report([], [])["abstain_rate"] == 0.0, "Empty lists must give abstain_rate 0.0, not a division error."
    with pytest.raises(ValueError):
        agreement_report([True], [True, False])
