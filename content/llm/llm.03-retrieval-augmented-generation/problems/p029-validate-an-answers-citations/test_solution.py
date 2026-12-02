from solution import validate_answer

SRC = [{"n": 1, "title": "Refunds", "page": 2, "text": "Approved returns are reimbursed within 7 business days. Refunds are never paid in cash."},
       {"n": 2, "title": "Repairs", "page": 1, "text": "A broken zip can be repaired by our workshop for a flat fee of $12."}]
GOOD = {"answerable": True, "answer": "A zip repair costs a flat fee of $12.", "citations": [2], "quotes": ["for a flat fee of $12"]}


def with_(**kw):
    return {**GOOD, **kw}


def test_a_valid_answer_and_an_honest_refusal_pass():
    assert validate_answer(GOOD, SRC) == [], "A valid, well-cited answer must give no problems: check you do not report false alarms."
    assert validate_answer({"answerable": False, "answer": "", "citations": [], "quotes": []}, SRC) == [], "a refusal needs no citations."


def test_the_answerable_flag_must_be_a_bool():
    assert validate_answer(with_(answerable="yes"), SRC) == ["'answerable' must be true or false"], "A non-bool 'answerable' must give exactly the message \"'answerable' must be true or false\"."


def test_citations_must_exist():
    assert "citations" in validate_answer(with_(citations=[]), SRC)[0], "An answerable reply with an empty citations list must be reported, and the problem must mention 'citations'."
    assert "citations" in validate_answer(with_(citations=["2"]), SRC)[0], "citations are integers."
    p = validate_answer(with_(citations=[2, 5]), SRC)
    assert len(p) == 1 and "[5]" in p[0] and "does not match any source" in p[0], "a citation to a source that does not exist."


def test_quotes_must_appear_in_the_cited_sources():
    p = validate_answer(with_(quotes=["for a flat  FEE of $12"]), SRC)
    assert p == [], "compare quotes after lowercasing and collapsing whitespace."
    p = validate_answer(with_(quotes=["repairs are free"]), SRC)
    assert len(p) == 1 and "quote" in p[0] and "repairs are free" in p[0], "A quote that is not in the cited sources must give exactly one problem that mentions 'quote' and shows the quote."
    p = validate_answer(with_(citations=[1]), SRC)
    assert any("quote" in x for x in p), "the quote is in source 2, but the answer cites source 1."


def test_numbers_must_appear_in_the_cited_sources():
    p = validate_answer(with_(answer="A zip repair costs a flat fee of $15."), SRC)
    assert any("numbers" in x and "15" in x for x in p), "an invented number (15) must be caught."


def test_most_of_the_answer_must_be_supported():
    p = validate_answer(with_(answer="Our friendly staff fix zippers quickly, usually overnight, costing twelve."), SRC)
    assert any("%" in x and "words" in x for x in p), "an answer whose words are mostly not in the sources is not grounded."
    assert validate_answer(with_(answer="Zip repair: flat fee $12, done by the workshop."), SRC) == [], "A short answer whose words all come from the cited source must not be flagged as unsupported."


def test_several_problems_are_reported_together():
    p = validate_answer(with_(answer="It costs $15 and repairs are free.", quotes=["repairs are free"]), SRC)
    assert len(p) >= 2, "after the citation checks, report every problem at once (they all go back to the model)."
