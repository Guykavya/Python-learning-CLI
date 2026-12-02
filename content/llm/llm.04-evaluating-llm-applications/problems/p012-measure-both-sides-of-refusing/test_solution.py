from solution import refusal_rates


def rec(answerable, refused):
    return {"answerable": answerable, "refused": refused}


def test_hand_checked():
    records = [rec(True, True)] * 3 + [rec(True, False)] * 7 + [rec(False, False)] + [rec(False, True)] * 3
    assert refusal_rates(records) == {"false_answer_rate": 0.25, "n_unanswerable": 4, "wrong_refusal_rate": 0.3, "n_answerable": 10}, "false_answer_rate = answered unanswerable cases / unanswerable cases; wrong_refusal_rate = refused answerable cases / answerable cases. Check each denominator."


def test_the_two_rates_use_different_denominators():
    r = refusal_rates([rec(True, True), rec(False, False)])
    assert r["wrong_refusal_rate"] == 1.0 and r["false_answer_rate"] == 1.0, "one answerable case refused: 1/1; one unanswerable answered: 1/1."


def test_an_empty_group_is_none_not_zero():
    only_answerable = refusal_rates([rec(True, False), rec(True, True)])
    assert only_answerable["false_answer_rate"] is None and only_answerable["n_unanswerable"] == 0, "no unanswerable cases: the false answer rate is unknown, not 0."
    assert refusal_rates([rec(False, True)])["wrong_refusal_rate"] is None, "With no answerable case, wrong_refusal_rate must be None, not 0.0 and not a division error."
    assert refusal_rates([]) == {"false_answer_rate": None, "n_unanswerable": 0, "wrong_refusal_rate": None, "n_answerable": 0}, "An empty record list must give None for both rates and 0 for both counts."


def test_refusing_everything_looks_perfect_on_one_side_only():
    always_refuse = [rec(True, True)] * 5 + [rec(False, True)] * 5
    assert refusal_rates(always_refuse)["false_answer_rate"] == 0.0 and refusal_rates(always_refuse)["wrong_refusal_rate"] == 1.0, "A model that refuses everything has false_answer_rate 0.0 but wrong_refusal_rate 1.0: do not mix the two groups."
