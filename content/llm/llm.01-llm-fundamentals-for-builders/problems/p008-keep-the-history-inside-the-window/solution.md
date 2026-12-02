## Approach

Newest-first greedy keeps the most recent context, which usually matters most for the next answer. Two guards protect the conversation: the **newest** message is never silently dropped (a `ContextTooLong` tells the caller the input itself is too big), and the sent history **starts with a user message** (several APIs reject a conversation that starts with an assistant turn).

## Code

```python
import math

FRAMING = 4


class ContextTooLong(Exception):
    """Even the newest message does not fit in the input budget."""


def estimate_tokens(text):
    return math.ceil(len(text) / 4) if text else 0


def fit_history(messages, window, max_tokens, counter=estimate_tokens):
    if not messages:
        return []
    if messages[-1]["role"] != "user":
        raise ValueError("the newest message must be a user message")
    budget = window - max_tokens
    kept, total = [], 0
    for m in reversed(messages):
        cost = counter(m["content"]) + FRAMING
        if total + cost > budget:
            break
        kept.append(m)
        total += cost
    if not kept:
        raise ContextTooLong(f"the newest message needs {counter(messages[-1]['content']) + FRAMING} tokens but the input budget is {budget}")
    kept.reverse()
    while kept and kept[0]["role"] != "user":
        kept.pop(0)
    return kept
```

## Cost

`O(number of kept messages)`.

## Another way

This is the chapter's sliding window by token budget instead of by message count: the cost per call is bounded by the budget, so a chat of any length costs a bounded amount per turn instead of growing (problem p007). What it loses: everything older, including the user's **first** instruction. Pin the system prompt (it is passed separately, so it is never dropped) and consider a summary of the old part (a later module).
