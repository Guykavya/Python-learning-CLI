import re


def negation_features(text, scope=1):
    return " ".join(re.findall(r"[a-z0-9']+", text.lower()))
