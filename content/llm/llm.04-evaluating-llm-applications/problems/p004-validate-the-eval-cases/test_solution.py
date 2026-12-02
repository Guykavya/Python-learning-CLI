from solution import EvalCase, validate_cases

DOCS = [{"id": "returns", "title": "Returns", "sections": [("Window", "You may return unused items within 30 days."), ("Refunds", "Refunds take 7 business days.")]},
        {"id": "shipping", "title": "Shipping", "sections": [("Domestic", "Orders over $75 ship free.")]}]


def case(i, q="How long?", a=True, d="returns", p="30 days", **kw):
    return EvalCase(i, q, a, d if a else kw.pop("gold_doc", None), p if a else kw.pop("gold_phrase", None), **kw)


def test_a_clean_dataset():
    cases = [case("c1"), case("c2", "How fast?", p="7 business days"), case("c3", "Free shipping?", d="shipping", p="ship free"), case("u1", "Do you sell ropes?", a=False)]
    assert validate_cases(cases, DOCS) == [], "A clean dataset must give no problems: check you do not report false alarms."


def test_the_gold_phrase_must_be_in_the_gold_document():
    assert validate_cases([case("q1", p="40 days")], DOCS) == ["q1: the gold phrase '40 days' is not in returns"], "The gold phrase must be searched in the text of the gold document; report \"<id>: the gold phrase '<phrase>' is not in <doc>\" exactly."
    assert validate_cases([case("q2", p="7 BUSINESS days")], DOCS) == [], "the comparison is not case sensitive."
    assert validate_cases([case("q3", d="shipping", p="30 days")], DOCS) == ["q3: the gold phrase '30 days' is not in shipping"], "the phrase exists in ANOTHER document: still wrong."


def test_unknown_document_and_missing_fields():
    assert validate_cases([case("q1", d="warranty")], DOCS) == ["q1: gold document 'warranty' does not exist"], "A gold document id that is not in the library must give \"<id>: gold document '<doc>' does not exist\"."
    assert validate_cases([EvalCase("q2", "How long?", True)], DOCS) == ["q2: an answerable case needs gold_doc and gold_phrase"], "An answerable case with no gold_doc or gold_phrase needs its own problem message, and must not crash on None."
    assert validate_cases([EvalCase("q3", "How long?", True, "returns", "")], DOCS) == ["q3: an answerable case needs gold_doc and gold_phrase"], "An empty gold_phrase counts as missing, like None."


def test_unanswerable_cases_must_not_have_a_gold_answer():
    bad = EvalCase("u1", "Do you sell ropes?", False, "returns", None)
    assert validate_cases([bad], DOCS) == ["u1: an unanswerable case must not have a gold answer"], "An unanswerable case that has a gold_doc must get the 'must not have a gold answer' problem."
    assert validate_cases([EvalCase("u2", "Do you sell ropes?", False, None, "ropes")], DOCS) == ["u2: an unanswerable case must not have a gold answer"], "An unanswerable case that has a gold_phrase must also get the 'must not have a gold answer' problem."


def test_ids_and_questions():
    out = validate_cases([case("c1"), case("c1", "How fast?", p="7 business days")], DOCS)
    assert out == ["c1: duplicate id"], "the SECOND case with an id is the duplicate."
    assert validate_cases([case("q1", "How long")], DOCS) == ["q1: the question does not end with '?'"], "A question without a final '?' must give \"<id>: the question does not end with '?'\"."
    assert validate_cases([case("q1", "   ")], DOCS) == ["q1: the question is empty"], "an empty question is one problem, not two."


def test_every_problem_of_a_case_is_reported_in_order():
    bad = EvalCase("z", "no question mark", True, "nope", "x")
    assert validate_cases([bad], DOCS) == ["z: the question does not end with '?'", "z: gold document 'nope' does not exist"], "A case with several problems must report all of them, in the order: question first, then the gold document."
