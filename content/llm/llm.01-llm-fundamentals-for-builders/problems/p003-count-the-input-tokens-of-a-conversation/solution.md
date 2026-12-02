## Approach

The bill is `Σ (tokens of the content + framing)`. The framing is small per message but adds up in long conversations (problem p007). Injecting the counter means the same function works with the rough rule now and a real tokenizer later.

## Code

```python
import math

FRAMING = 4


def estimate_tokens(text):
    return math.ceil(len(text) / 4) if text else 0


def count_input(messages, system=None, counter=estimate_tokens):
    total = sum(counter(m["content"]) + FRAMING for m in messages)
    if system:
        total += counter(system) + FRAMING
    return total
```

## Cost

One pass over the messages.

## Another way

Real providers report the exact input count in the reply's `usage`; use it when you can and your own estimate when you must decide **before** calling. The chapter's example: a 33-character question is 13 input tokens, not 9.
