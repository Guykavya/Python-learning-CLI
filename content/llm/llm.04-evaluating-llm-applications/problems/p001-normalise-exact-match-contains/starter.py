import re
from collections import Counter


def words(text):
    return text.split()


def normalise(text):
    return text.lower().strip()


def exact_match(pred, gold):
    return pred == gold


def contains_phrase(pred, phrase):
    return phrase in pred
