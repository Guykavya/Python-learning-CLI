import pytest

from solution import billed_input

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


def brute(turns, user_tokens, reply_tokens):
    u, a = user_tokens + 4, reply_tokens + 4
    return sum(k * u + (k - 1) * a for k in range(1, turns + 1))


def test_hand_example():
    assert billed_input(1, 60, 150) == 64, "the first call sends one user message: 60 + 4."
    assert billed_input(3, 60, 150) == 846, "64 + 282 + 500."
    assert billed_input(0, 60, 150) == 0, "With zero calls nothing is sent, so the billed input must be 0: handle n == 0 without adding the system prompt."


def test_agrees_with_a_loop_for_every_length():
    for turns in range(1, 31):
        assert billed_input(turns, 60, 150) == brute(turns, 60, 150), f"{turns} turns: call n carries n user messages and n-1 replies."
    assert billed_input(7, 0, 0) == 4 * 7 * 7, "empty messages still cost 4 framing tokens each: 7 calls with 1, 3, 5, ... messages."


def test_the_growth_is_quadratic():
    r = billed_input(200, 60, 150) / billed_input(100, 60, 150)
    assert 3.9 < r < 4.1, f"doubling the number of turns should about quadruple the total, got x{r:.2f}."


def test_it_matches_a_real_run_through_the_fake_model():
    def fake_text(n_tokens):
        return "word " * (n_tokens * 4 // 5)

    llm = FakeLLM(replies=lambda msgs: fake_text(150), context_window=10**9)
    history, billed = [], 0
    for _ in range(8):
        history.append({"role": "user", "content": fake_text(60)})
        r = llm.complete(history, max_tokens=500)
        history.append({"role": "assistant", "content": r.text})
        billed += r.usage.input_tokens
    assert billed == billed_input(8, 60, 150), "the formula must equal what the fake model really billed."


def test_invalid_input():
    for args in [(-1, 10, 10), (3, -1, 10), (3, 10, -5)]:
        with pytest.raises(ValueError):
            billed_input(*args)
