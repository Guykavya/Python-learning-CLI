from dataclasses import dataclass

import pytest

from solution import route

import math
from dataclasses import dataclass


class ContextTooLong(Exception):
    pass


class RateLimited(Exception):
    pass


def estimate_tokens(text):
    return math.ceil(len(text) / 4) if text else 0


FRAMING = 4


def input_tokens(messages, system=None, counter=estimate_tokens):
    total = sum(counter(m["content"]) + FRAMING for m in messages)
    return total + (counter(system) + FRAMING if system else 0)


@dataclass(frozen=True)
class Usage:
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class Reply:
    text: str
    usage: Usage
    stop_reason: str
    latency_s: float


class FakeLLM:
    def __init__(self, replies=("OK.",), *, context_window=8000, ttft_s=0.4, tokens_per_s=60.0, counter=estimate_tokens, fail_first=()):
        self.replies, self.context_window = replies, context_window
        self.ttft_s, self.tokens_per_s, self.counter = ttft_s, tokens_per_s, counter
        self.fail_first = list(fail_first)
        self.calls = []
        self._n = 0

    def complete(self, messages, *, system=None, max_tokens=256, temperature=1.0):
        if self.fail_first:
            raise self.fail_first.pop(0)
        n_in = input_tokens(messages, system, self.counter)
        if n_in > self.context_window:
            raise ContextTooLong(f"input is {n_in} tokens but the context window is {self.context_window}")
        text = self.replies(messages) if callable(self.replies) else self.replies[self._n % len(self.replies)]
        self._n += 1
        stop = "end_turn"
        if self.counter(text) > max_tokens:
            text, stop = text[: max_tokens * 4], "max_tokens"
        n_out = self.counter(text)
        reply = Reply(text, Usage(n_in, n_out), stop, self.ttft_s + n_out / self.tokens_per_s)
        self.calls.append(reply)
        return reply


@dataclass(frozen=True)
class Price:
    input_per_m: float
    output_per_m: float
    cached_input_per_m: float = None


PS, PL = Price(1.0, 5.0, 0.1), Price(15.0, 75.0, 1.5)
QUESTIONS = [f"Question number {i}: what is the answer?" for i in range(10)]
HARD = {1, 4, 5, 8}                                           # the small model answers these badly


def small_script(msgs):
    i = int(msgs[-1]["content"].split()[2].rstrip(":"))
    return "no idea" if i in HARD else f"A: small answer {i}"


def valid(reply):
    return None if reply.text.startswith("A:") else "does not start with 'A:'"


def make():
    return FakeLLM(replies=small_script), FakeLLM(replies=lambda msgs: "A: a careful answer from the large model")


def cost_of(llm, price):
    return sum((r.usage.input_tokens * price.input_per_m + r.usage.output_tokens * price.output_per_m) / 1e6 for r in llm.calls)


def test_good_small_replies_never_reach_the_large_model():
    small, large = make()
    out = route(QUESTIONS[0], small, large, valid, PS, PL)
    assert out["model"] == "small" and out["escalated"] is False and out["valid"] is True and out["text"] == "A: small answer 0", "A valid small reply must be returned as it is: model small, not escalated, valid, and text from the small model."
    assert len(large.calls) == 0, "the large model must not be called when the small reply passes."
    assert out["cost"] == pytest.approx(cost_of(small, PS), rel=1e-9), "A non-escalated request costs only the small call: do not add the large model price."


def test_failed_validation_escalates_and_both_calls_are_paid():
    small, large = make()
    out = route(QUESTIONS[1], small, large, valid, PS, PL)
    assert out["model"] == "large" and out["escalated"] is True and out["valid"] is True and out["text"].startswith("A: a careful"), "When the small reply fails validation, ask the large model and return its valid reply with model large and escalated True."
    assert len(small.calls) == 1 and len(large.calls) == 1, "Escalation means exactly one call to each model: do not retry the small model and do not call the large one twice."
    assert out["cost"] == pytest.approx(cost_of(small, PS) + cost_of(large, PL), rel=1e-9), "an escalated request costs the small call PLUS the large call."


def test_ten_questions_escalate_exactly_the_hard_ones():
    small, large = make()
    outs = [route(q, small, large, valid, PS, PL) for q in QUESTIONS]
    assert [o["escalated"] for o in outs] == [i in HARD for i in range(10)], "escalate exactly when the small reply fails validation."
    assert len(large.calls) == 4 and len(small.calls) == 10, "The 4 hard questions must reach the large model (4 calls) and every question must go to the small model first (10 calls)."
    assert sum(o["cost"] for o in outs) == pytest.approx(cost_of(small, PS) + cost_of(large, PL), rel=1e-9), "Total cost over the ten questions is the sum of the per-request costs: each escalated request pays both the small and the large call."
    cheap = sum(o["cost"] for o in outs)
    always_large = sum((15.0 * r.usage.input_tokens + 75.0 * r.usage.output_tokens) / 1e6 for r in large.calls) / 4 * 10
    assert cheap < always_large, "with 40% escalation the cascade is still cheaper than sending everything to the large model."


def test_a_cut_off_small_reply_escalates_even_if_it_looks_valid():
    small = FakeLLM(replies=["A: " + "x" * 400])
    large = FakeLLM(replies=["A: short"])
    out = route("Question number 0: why?", small, large, valid, PS, PL, max_tokens=10)
    assert out["escalated"] is True and out["model"] == "large", "a reply cut off by max_tokens is not acceptable, whatever the validator says."
    assert small.calls[0].stop_reason == "max_tokens", "The small model must have been called with the max_tokens limit so its reply was cut off (stop_reason max_tokens): pass max_tokens to the model."


def test_a_large_reply_that_also_fails_is_reported_as_not_valid():
    small = FakeLLM(replies=["bad"])
    large = FakeLLM(replies=["also bad"])
    out = route("Question number 0: why?", small, large, valid, PS, PL)
    assert out["escalated"] is True and out["valid"] is False and out["text"] == "also bad", "return the large reply and say that it is not valid."
