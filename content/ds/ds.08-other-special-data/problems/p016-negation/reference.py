import re


def negation_features(text, scope=1):
    out, left = [], 0
    for w in re.findall(r"[a-z0-9']+|[.,;:!?]", text.lower()):
        if w in ".,;:!?":
            left = 0
            continue
        if left > 0:
            out.append("not_" + w)
            left -= 1
        else:
            out.append(w)
        if w in ("not", "never"):
            left = scope
    return " ".join(out)
