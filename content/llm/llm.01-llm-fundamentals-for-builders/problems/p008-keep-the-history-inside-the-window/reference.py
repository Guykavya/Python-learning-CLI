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
