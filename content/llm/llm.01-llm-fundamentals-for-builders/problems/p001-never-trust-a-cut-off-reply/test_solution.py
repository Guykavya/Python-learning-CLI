import pytest

from solution import Truncated, complete_or_raise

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

MSG = [{"role": "user", "content": "Tell me about tokens."}]


def test_a_complete_reply_is_returned():
    llm = FakeLLM(replies=["A token is a small piece of text."])
    assert complete_or_raise(llm, MSG, 100) == "A token is a small piece of text.", "A reply that finished normally must be returned as it is: do not raise when stop_reason is not max_tokens."
    assert len(llm.calls) == 1, "make exactly one call."


def test_a_cut_off_reply_raises_and_the_message_names_the_cap():
    llm = FakeLLM(replies=["x" * 400])
    with pytest.raises(Truncated) as e:
        complete_or_raise(llm, MSG, 5)
    assert "5" in str(e.value), "the message should name the cap (max_tokens=5)."
    assert len(llm.calls) == 1, "do not retry here: one call only."


def test_the_cap_is_passed_to_the_model():
    llm = FakeLLM(replies=["y" * 400])
    with pytest.raises(Truncated):
        complete_or_raise(llm, MSG, 10)
    assert llm.calls[0].usage.output_tokens == 10, "pass max_tokens=max_tokens to llm.complete (the default 256 would not cut a 100-token reply)."


def test_a_reply_that_exactly_fits_is_complete():
    llm = FakeLLM(replies=["z" * 20])                       # 5 tokens
    assert complete_or_raise(llm, MSG, 5) == "z" * 20, "5 tokens with max_tokens=5 fits: stop_reason is end_turn, not max_tokens."


def test_other_errors_pass_through():
    llm = FakeLLM(context_window=10)
    with pytest.raises(ContextTooLong):
        complete_or_raise(llm, [{"role": "user", "content": "x" * 400}], 50)
