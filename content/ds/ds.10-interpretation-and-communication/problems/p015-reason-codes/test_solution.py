import numpy as np

from solution import reason_codes

NAMES = ["utilisation", "age", "income", "debt_ratio"]
TEXTS = {"utilisation": "high use of credit", "income": "low income", "debt_ratio": "high debt", "age": "age"}


def test_the_hand_example():
    out = reason_codes(np.array([0.9, 1.5, -0.4, 0.3]), NAMES, TEXTS, forbidden=("age",), k=3)
    assert out == [("utilisation", "high use of credit", 0.9), ("debt_ratio", "high debt", 0.3)], f"age is forbidden and income lowers the risk, so neither may appear: got {out}."
    assert all(isinstance(c, float) for _, _, c in out), "return the contribution as a Python float."


def test_forbidden_features_never_appear_even_when_they_are_the_largest():
    out = reason_codes([5.0, 4.0, 3.0, 2.0], NAMES, TEXTS, forbidden=("utilisation", "age"), k=3)
    assert [n for n, _, _ in out] == ["income", "debt_ratio"], "skip the sensitive features and continue down the list."


def test_only_risk_increasing_features_and_at_most_k():
    assert reason_codes([-1.0, -0.5, 0.0, 0.0], NAMES, TEXTS) == [], "nothing pushes the risk up: no reasons (zero is not a reason either)."
    out = reason_codes([0.5, 0.6, 0.7, 0.8], NAMES, TEXTS, k=2)
    assert [n for n, _, _ in out] == ["debt_ratio", "income"], "the k largest, largest first."
    assert len(reason_codes([0.5, 0.6, 0.7, 0.8], NAMES, TEXTS, k=10)) == 4, "asking for more reasons than there are risk-increasing features must return only those that exist (all 4 here)."


def test_a_feature_without_approved_text_is_skipped():
    texts = {"utilisation": "high use of credit"}
    out = reason_codes([0.9, 0.8, 0.7, 0.6], NAMES, texts, k=3)
    assert out == [("utilisation", "high use of credit", 0.9)], "no approved wording, no reason."


def test_the_inputs_are_not_changed():
    phi = np.array([0.9, 1.5, -0.4, 0.3])
    before = phi.copy()
    reason_codes(phi, NAMES, TEXTS, forbidden=("age",))
    assert np.array_equal(phi, before), "do not sort the caller's array in place."
