import pytest

from solution import ContextTooLong, estimate_tokens, fit_history

import math
from dataclasses import dataclass




class RateLimited(Exception):
    pass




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


def conv(*sizes):
    """Messages whose cost is size tokens + 4: user, assistant, user, ... (size in tokens)."""
    return [{"role": "user" if i % 2 == 0 else "assistant", "content": "x" * (4 * s)} for i, s in enumerate(sizes)]


def test_the_hand_example_drops_a_leading_assistant_message():
    m = conv(10, 20, 10, 20, 10)                                # costs 14, 24, 14, 24, 14
    out = fit_history(m, 60, 10)
    assert out == [m[-1]], "budget 50: 14 + 24 + 14 = 52 does not fit; the kept [assistant, user] must not start with an assistant."


def test_exact_fit_keeps_the_messages():
    m = conv(10, 20, 10, 20, 10)
    assert fit_history(m, 62, 10) == m[2:], "budget 52: the newest three cost exactly 52 and fit (at most the budget)."
    assert fit_history(m, 10_000, 10) == m, "everything fits: everything is kept."


def test_never_drops_the_newest_message():
    m = conv(10, 20, 10)
    assert fit_history(m, 24, 10) == [m[-1]], "budget 14: the newest message alone fits exactly."
    with pytest.raises(ContextTooLong):
        fit_history(m, 23, 10)


def test_input_is_not_changed_and_validated():
    m = conv(10, 20, 10)
    before = list(m)
    fit_history(m, 40, 10)
    assert m == before, "fit_history must not change the list you were given: build and return a new list instead of deleting from the input."
    assert fit_history([], 100, 10) == [], "An empty history is valid and must give an empty list, not an error."
    with pytest.raises(ValueError):
        fit_history(conv(10, 20), 1000, 10)


def test_the_counter_is_injected():
    m = [{"role": "user", "content": "one two three"}, {"role": "assistant", "content": "four five"}, {"role": "user", "content": "six"}]
    words = lambda t: len(t.split())
    assert fit_history(m, 100, 0, counter=words) == m, "use the injected counter: costs 7, 6 and 5."
    assert fit_history(m, 18, 0, counter=words) == m, "budget 18 = 5 + 6 + 7: everything fits."
    assert fit_history(m, 11, 0, counter=words) == m[2:], "budget 11: 5 (newest) + 6 (assistant) = 11 fits but the kept suffix starts with an assistant: drop it."


def test_thirty_turns_never_overflow_the_fake_model():
    window, cap = 1000, 200
    llm = FakeLLM(replies=lambda msgs: "word " * 120, context_window=window)                 # 150-token replies
    history = []
    for turn in range(30):
        history.append({"role": "user", "content": "word " * 48})                            # 60-token questions
        sent = fit_history(history, window, cap)
        assert sent[0]["role"] == "user" and sent[-1] is history[-1], f"Turn {turn}: the sent history must start with a user message and end with the newest message (the same object as history[-1])."
        r = llm.complete(sent, max_tokens=cap)                                               # must not raise ContextTooLong
        assert r.usage.input_tokens <= window - cap, "the sent history must leave room for the reply."
        history.append({"role": "assistant", "content": r.text})
    assert len(llm.calls) == 30, "Every one of the 30 turns must call the model exactly once."
