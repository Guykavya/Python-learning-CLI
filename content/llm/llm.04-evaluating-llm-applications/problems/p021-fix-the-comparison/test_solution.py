import pytest

from solution import compare_runs


def runs(base_bits, new_bits):
    return {f"c{i}": b for i, b in enumerate(base_bits)}, {f"c{i}": b for i, b in enumerate(new_bits)}


def test_bug_averages_over_different_case_sets():
    base, new = runs([1, 1, 0, 0], [1, 1, 0, 0])
    base["only_base_1"] = 0
    base["only_base_2"] = 0
    new["only_new"] = 1
    r = compare_runs(base, new)
    assert r["n"] == 4 and r["diff"] == 0.0, f"the runs are identical on the 4 shared cases (diff 0), but the extra cases changed the averages: diff {r['diff']:.3f}. Compare on the shared ids only."
    assert r["unmatched"] == ["only_base_1", "only_base_2", "only_new"], "report the ids that are in only one run."


def test_bug_ties_are_not_improvements():
    base, new = runs([1] * 8 + [0, 0], [1] * 8 + [1, 1])
    r = compare_runs(base, new)
    assert (r["improved"], r["worsened"], r["ties"]) == (2, 0, 8), f"8 cases did not change: they are ties, not improvements (got improved={r['improved']})."
    assert r["verdict"] == "unclear", "2 better and 0 worse is p = 0.5: nothing is proven."


def test_bug_the_p_value_is_two_sided():
    base, new = runs([0] * 8 + [1] * 2, [1] * 8 + [0] + [1])
    r = compare_runs(base, new)
    assert (r["improved"], r["worsened"]) == (8, 1), "Count improved (new above base) and worsened (new below base) separately; unchanged cases are ties."
    assert r["p_value"] == pytest.approx(20 / 512), "8 better and 1 worse: p = 0.0391 two-sided (a one-sided value would be 0.0195)."
    base, new = runs([0] * 7 + [1] * 3, [1] * 7 + [0] + [1] * 2)
    r = compare_runs(base, new)
    assert r["p_value"] == pytest.approx(2 * 9 / 256) and r["verdict"] == "unclear", "7 better and 1 worse: two-sided p = 0.0703, not significant (one-sided 0.035 would claim 'better')."


def test_a_clear_win_a_clear_loss_and_empty():
    base, new = runs([0] * 10, [1] * 10)
    r = compare_runs(base, new)
    assert r["verdict"] == "better" and r["diff"] == 1.0 and r["p_value"] == pytest.approx(2 / 1024), "Ten wins and no losses must give the verdict 'better', diff 1.0 and a two-sided p of 2/1024."
    assert compare_runs(new, base)["verdict"] == "worse", "Swapping the two runs must turn a win into the verdict 'worse'."
    assert compare_runs({"a": 1}, {"b": 1}) == {"n": 0, "unmatched": ["a", "b"], "improved": 0, "worsened": 0, "ties": 0, "diff": 0.0, "p_value": 1.0, "verdict": "unclear"}, "With no shared ids return n 0, the unmatched ids sorted, zero counts, diff 0.0, p_value 1.0 and the verdict 'unclear'."
