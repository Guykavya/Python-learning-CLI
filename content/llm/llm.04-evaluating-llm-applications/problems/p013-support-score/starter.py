import re
from collections import Counter


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())


STOP = {"a", "an", "the", "is", "are", "of", "to", "in", "and", "or", "it", "for", "on", "with", "that", "this", "be", "by", "at"}


def support_score(answer, sources):
    return 1.0
