import re

ABBREVIATIONS = {"e.g.", "i.e.", "etc.", "Dr.", "Mr.", "Mrs.", "Ms.", "vs.", "No."}


def split_sentences(text):
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$-])", text.strip()) if p.strip()]
    out = []
    for p in parts:
        if out and out[-1].split()[-1] in ABBREVIATIONS:
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    return out
