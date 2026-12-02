import re
from collections import Counter


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())


def normalise(text: str) -> str:
    return " ".join(words(text))



def exact_match(pred, gold):
    return normalise(pred) == normalise(gold)


def contains_phrase(pred, phrase):
    return normalise(phrase) in normalise(pred)
