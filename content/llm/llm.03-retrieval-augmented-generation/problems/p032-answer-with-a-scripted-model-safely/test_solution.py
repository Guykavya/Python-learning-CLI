import json

from solution import REFUSAL, Answer, answer_with_llm

SRC = [{"n": 1, "title": "Refunds", "page": 2, "text": "Approved returns are reimbursed within 7 business days. Refunds are never paid in cash."},
       {"n": 2, "title": "Repairs", "page": 1, "text": "A broken zip can be repaired by our workshop for a flat fee of $12."}]
GOOD = {"answerable": True, "answer": "A zip repair costs a flat fee of $12.", "citations": [2], "quotes": ["for a flat fee of $12"]}
Q = "How much does a zip repair cost?"


def scripted(*replies):
    """A scripted 'model': returns the replies in order and records the messages it was sent."""
    seen = []

    def llm(system, messages):
        seen.append([dict(m) for m in messages])
        return replies[len(seen) - 1]
    return llm, seen


def test_a_good_reply_is_accepted():
    llm, seen = scripted("Here it is: " + json.dumps(GOOD))
    a = answer_with_llm(llm, Q, SRC)
    assert a.answerable and a.text == GOOD["answer"] and a.citations == [2] and a.quotes == GOOD["quotes"], "A valid reply must be accepted and turned into an Answer with the text, citations and quotes of the JSON."
    assert len(seen) == 1 and seen[0][0]["content"].endswith("Question: " + Q), "the prompt is built with build_prompt."


def test_an_invented_citation_is_repaired_once():
    bad = {**GOOD, "citations": [3]}
    llm, seen = scripted(json.dumps(bad), json.dumps(GOOD))
    a = answer_with_llm(llm, Q, SRC)
    assert a.answerable and a.citations == [2], "the second, valid reply is used."
    assert len(seen) == 2 and [m["role"] for m in seen[1]] == ["user", "assistant", "user"], "A repair retry sends 3 messages: the original question, the model's bad reply, then your rejection message."
    assert seen[1][2]["content"].startswith("That reply was rejected: citation [3]"), "send the problems back to the model."


def test_still_invalid_becomes_a_refusal_never_an_unchecked_answer():
    quote_bad = {**GOOD, "quotes": ["repairs are free"]}
    llm, seen = scripted(json.dumps(quote_bad), json.dumps({**GOOD, "answer": "It costs $15."}))
    a = answer_with_llm(llm, Q, SRC)
    assert not a.answerable and a.text == REFUSAL and a.citations == [], "after max_tries invalid replies: refuse."
    assert a.problems and "numbers" in a.problems[0], "keep the last problems for the logs."
    assert len(seen) == 2, "max_tries defaults to 2: call the model twice, no more."


def test_unparseable_replies_count_as_problems():
    llm, seen = scripted("I think it is twelve dollars.", "still no JSON")
    a = answer_with_llm(llm, Q, SRC)
    assert not a.answerable and "JSON" in a.problems[0], "A reply with no JSON must be a refusal and the problem must mention 'JSON'."
    assert "That reply was rejected: no JSON object" in seen[1][2]["content"], "The repair message must start with 'That reply was rejected: ' followed by the problem text."


def test_a_model_refusal_passes_through():
    llm, _ = scripted(json.dumps({"answerable": False, "answer": "", "citations": [], "quotes": []}))
    a = answer_with_llm(llm, "Do you sell climbing ropes?", SRC)
    assert a == Answer(REFUSAL, [], False), "A refusal from the model must give Answer(REFUSAL, [], False): normalise its text and citations."


def test_max_tries_is_respected():
    llm, seen = scripted("x", "y", "z", json.dumps(GOOD))
    assert answer_with_llm(llm, Q, SRC, max_tries=3).answerable is False and len(seen) == 3, "With max_tries=3 and three bad replies, stop after exactly 3 calls and refuse."
