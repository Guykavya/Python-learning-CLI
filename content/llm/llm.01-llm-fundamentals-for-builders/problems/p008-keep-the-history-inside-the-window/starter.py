import math

FRAMING = 4


class ContextTooLong(Exception):
    pass


def estimate_tokens(text):
    return math.ceil(len(text) / 4) if text else 0


def fit_history(messages, window, max_tokens, counter=estimate_tokens):
    return list(messages)
