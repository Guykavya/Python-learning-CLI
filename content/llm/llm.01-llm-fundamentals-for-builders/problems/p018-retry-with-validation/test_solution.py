import json

from solution import checked_call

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

ASK = [{"role": "user", "content": "Extract the total as JSON."}]


def validate_json(reply):
    try:
        data = json.loads(reply.text)
    except json.JSONDecodeError as e:
        return f"not JSON ({e.msg})"
    return None if isinstance(data.get("total"), (int, float)) else "missing numeric field 'total'"


def test_the_chapter_example_bad_bad_good():
    llm = FakeLLM(replies=["Sure! The total is 42.", '{"total": "42"}', '{"total": 42}'])
    reply, attempts, billed = checked_call(llm, ASK, validate_json)
    assert reply.text == '{"total": 42}' and attempts == 3, "the third reply is the first valid one."
    assert billed == 130, f"input tokens billed over the three attempts should be 130 (each retry re-sends the growing conversation), got {billed}."


def test_first_try_success_costs_one_call():
    llm = FakeLLM(replies=['{"total": 7}'])
    reply, attempts, billed = checked_call(llm, ASK, validate_json)
    assert attempts == 1 and billed == llm.calls[0].usage.input_tokens and len(llm.calls) == 1, "A reply that passes on the first try costs exactly one call, and billed must be that call input tokens."


def test_a_hopeless_model_returns_none_after_all_tries():
    llm = FakeLLM(replies=["no idea"])
    reply, attempts, billed = checked_call(llm, ASK, validate_json)
    assert reply is None and attempts == 3 and len(llm.calls) == 3, "When every attempt fails, return None for the reply, after exactly 3 attempts (the default tries) and 3 calls."
    assert billed == 120, f"three failed attempts with growing history: 120 input tokens, got {billed}."
    assert checked_call(FakeLLM(replies=["no idea"]), ASK, validate_json, tries=1)[1] == 1, "tries is a limit on the number of calls."


def test_feedback_messages_are_appended_for_the_next_attempt():
    seen = []

    def script(msgs):
        seen.append([dict(m) for m in msgs])
        return "oops" if len(seen) < 3 else '{"total": 1}'

    original = list(ASK)
    checked_call(FakeLLM(replies=script), ASK, validate_json)
    assert [len(s) for s in seen] == [1, 3, 5], "after each failure add the failed reply and the feedback message."
    assert seen[1][1] == {"role": "assistant", "content": "oops"}, "The second attempt must send: the original message, the failed reply as an assistant message, then the feedback as a user message."
    assert seen[1][2] == {"role": "user", "content": "That was invalid: not JSON (Expecting value). Reply with valid JSON only."}, "The feedback text must be exactly: That was invalid: <the validator error>. Reply with valid JSON only."
    assert ASK == original, "do not change the caller's message list."


def test_a_truncated_reply_counts_as_invalid_even_if_the_validator_would_accept_it():
    llm = FakeLLM(replies=["y" * 400, '{"total": 1}'])
    reply, attempts, billed = checked_call(llm, ASK, lambda r: None, max_tokens=10)
    assert attempts == 2 and reply.text == '{"total": 1}', "a reply cut off by max_tokens is never accepted."
    assert llm.calls[0].stop_reason == "max_tokens", "The first call must have been made with the max_tokens limit so it was cut off: pass max_tokens on to llm.complete."


def test_billed_input_grows_with_each_retry():
    llm = FakeLLM(replies=["bad"])
    checked_call(llm, ASK, validate_json)
    ins = [c.usage.input_tokens for c in llm.calls]
    assert ins == sorted(ins) and len(set(ins)) == 3, f"each attempt re-sends the longer conversation: {ins}"
