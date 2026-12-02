import json
import math
import random

import pytest

import solution as S
from conftest import FakeProvider, LLMClient, VirtualClock, ok

DOC = "Invoice INV-001 from Acme Ltd, 2 widgets at 5 USD, total 10 USD, dated 1 March 2025."
GOOD = {"vendor": "Acme Ltd", "invoice_number": "INV-001", "currency": "USD", "date": "2025-03-01",
        "lines": [{"description": "Widget", "quantity": 2, "unit_price": 5.0}], "total": 10.0}


def run(*replies, **kw):
    clock = VirtualClock()
    provider = FakeProvider([ok(r) for r in replies], clock, repeat_last=True)
    client = LLMClient(provider.transport(), clock=clock, rng=random.Random(0))
    return provider, client


def billed(provider, replies):
    """What the fake provider billed: input of every request, output of every reply."""
    t = lambda s: math.ceil(len(s) / 4) if s else 0
    n_in = sum(sum(t(m["content"]) + 4 for m in body["messages"]) + t(body.get("system", "")) for body in provider.requests)
    return n_in, sum(t(r) for r in replies)


def test_a_clean_reply_needs_one_attempt():
    reply = json.dumps(GOOD)
    provider, client = run(reply)
    r = S.extract(client, DOC)
    assert r.attempts == 1 and r.repairs == [] and r.invoice.vendor == "Acme Ltd" and r.model == "fake-small", "A clean first reply must need 1 attempt, no repairs, and return the parsed invoice with the model name."
    assert (r.input_tokens, r.output_tokens) == billed(provider, [reply]), "input_tokens and output_tokens must be the billed tokens of the call that was made."


def test_one_repair_sends_the_problem_back():
    bad, good = "Sure! " + json.dumps({**GOOD, "total": 11.0}), json.dumps(GOOD)
    provider, client = run(bad, good)
    r = S.extract(client, DOC)
    assert r.attempts == 2 and len(r.repairs) == 1 and "total" in r.repairs[0], "the problem found is recorded in repairs."
    msgs = provider.requests[1]["messages"]
    assert [m["role"] for m in msgs] == ["user", "assistant", "user"], "the second request carries the document, the rejected reply and the complaint."
    assert msgs[1]["content"] == bad and msgs[2]["content"].startswith("That reply was rejected: ") and msgs[2]["content"].endswith("Reply again with ONE corrected JSON object only."), "The second request must contain the rejected reply as assistant message and a user message that starts with the rejection text and ends with the ask for ONE corrected JSON object."
    assert (r.input_tokens, r.output_tokens) == billed(provider, [bad, good]), "add up the tokens of EVERY attempt, failed ones included."


def test_an_invented_vendor_is_repaired_too():
    bad, good = json.dumps({**GOOD, "vendor": "Globex Corporation"}), json.dumps(GOOD)
    provider, client = run(bad, good)
    r = S.extract(client, DOC)
    assert r.attempts == 2 and "Globex Corporation" in r.repairs[0], "grounding problems go through the same repair path."


def test_a_cut_off_reply_is_not_repaired():
    provider, client = run(json.dumps(GOOD))
    with pytest.raises(S.ExtractionFailed) as e:
        S.extract(client, DOC, max_tokens=10)
    assert e.value.attempts == 1 and len(provider.requests) == 1, "asking again with the same cap would be cut off again: fail at once."
    assert e.value.problems == ["the reply was cut off at max_tokens"] and e.value.output_tokens == 10, "A cut-off reply must be reported as the problem \"the reply was cut off at max_tokens\" with the output tokens that were billed."


def test_gives_up_after_max_repairs_and_counts_every_token():
    replies = ["no idea", '{"vendor": ""}', json.dumps({**GOOD, "total": 99.0})]
    provider, client = run(*replies)
    with pytest.raises(S.ExtractionFailed) as e:
        S.extract(client, DOC, max_repairs=2)
    assert e.value.attempts == 3 and len(e.value.problems) == 3 and len(provider.requests) == 3, "max_repairs=2 allows 3 attempts in total."
    assert (e.value.input_tokens, e.value.output_tokens) == billed(provider, replies), "the failure still reports every token that was billed."
    with pytest.raises(S.ExtractionFailed) as e0:
        S.extract(run("no idea")[1], DOC, max_repairs=0)
    assert e0.value.attempts == 1, "With max_repairs=0 there is exactly one attempt."
