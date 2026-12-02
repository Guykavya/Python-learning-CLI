import math

FRAMING = 4


def estimate_tokens(text):
    return math.ceil(len(text) / 4) if text else 0


def count_input(messages, system=None, counter=estimate_tokens):
    total = sum(counter(m["content"]) + FRAMING for m in messages)
    if system:
        total += counter(system) + FRAMING
    return total
