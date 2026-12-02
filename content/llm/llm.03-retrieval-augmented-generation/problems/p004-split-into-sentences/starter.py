import re


def split_sentences(text):
    return [p.strip() for p in text.split(". ") if p.strip()]
