import pytest

from solution import EvalCase, diagnose

A = EvalCase("a", "How long is the warranty?", True, "warranty", "5-year")
U = EvalCase("u", "Do you sell ropes?", False)

CASES = [
    (A, ["warranty", "shipping"], True, False, "ok"),
    (A, ["shipping"], True, False, "ok"),
    (A, ["shipping", "returns"], False, True, "retrieval"),
    (A, ["shipping"], False, False, "retrieval"),
    (A, ["returns", "warranty"], False, True, "false_refusal"),
    (A, ["warranty"], False, False, "generation"),
    (U, ["shipping"], False, True, "correct_refusal"),
    (U, ["shipping"], False, False, "false_answer"),
]


@pytest.mark.parametrize("case,docs,correct,refused,expected", CASES)
def test_each_label(case, docs, correct, refused, expected):
    assert diagnose(case, docs, correct, refused) == expected, f"case {case.id!r}, retrieved {docs!r}, correct={correct}, refused={refused}: decide first whether the case is answerable, then whether the gold document was retrieved, then whether the model refused, then whether it was correct."


def test_sets_work_too_and_unanswerable_ignores_correct():
    assert diagnose(A, {"warranty"}, False, False) == "generation", "A set of retrieved documents must work like a list: test membership of the gold document."
    assert diagnose(U, [], True, True) == "correct_refusal", "for an unanswerable case only 'did it refuse?' matters."
