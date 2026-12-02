# Trace three FakeLLM calls

Chapter section 1.3. This problem is the module's `trace` assessment. The program below uses the chapter's `FakeLLM`. Hand-trace it and write **every line it prints**, in order, in `answer.txt`. Remember: tokens are `ceil(len(text) / 4)` (0 for an empty text), every message costs 4 extra tokens, a system prompt costs its tokens plus 4, and the latency is `ttft_s + output_tokens / tokens_per_s` with the defaults `ttft_s = 0.4` and `tokens_per_s = 60`.

```python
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

llm = FakeLLM(replies=[
    "A token is a small piece of text, often a word or part of a word, that a model reads and writes.",
    "Tokens are pieces of text.",
    "Hello!",
])
calls = [
    ([{"role": "user", "content": "In one sentence, what is a token?"}], None, 100),
    ([{"role": "user", "content": "Tell me about tokens."}], None, 5),
    ([{"role": "user", "content": "Hi"}], "Be brief.", 50),
]
for messages, system, cap in calls:
    r = llm.complete(messages, system=system, max_tokens=cap)
    print(r.usage.input_tokens, r.usage.output_tokens, r.stop_reason, "%.2f" % r.latency_s)
print(len(llm.calls), "calls recorded")
```

## Example

A call with the single user message `"Hi"` (2 characters = 1 token, plus 4 for the message) and no system prompt has `input_tokens = 5`.

## After you answer

In which call is the reply cut off, and which line of output is the only sign of it? What do you lose if you only print `r.text`?
