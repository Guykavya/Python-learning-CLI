import re
from collections import Counter


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())



def token_f1(pred, gold):
    return float(set(words(pred)) == set(words(gold)))
