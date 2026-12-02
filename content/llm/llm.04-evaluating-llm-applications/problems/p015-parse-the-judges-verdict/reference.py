import json
import re

POSITIVE, NEGATIVE = {"pass", "correct"}, {"fail", "incorrect"}


def parse_verdict(text):
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            data = json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            data = None
        if isinstance(data, dict) and isinstance(data.get("verdict"), str):
            v = data["verdict"].strip().lower()
            return True if v in POSITIVE else False if v in NEGATIVE else None
    found = set(re.findall(r"[a-z]+", text.lower()))
    pos, neg = bool(found & POSITIVE), bool(found & NEGATIVE)
    return True if pos and not neg else False if neg and not pos else None
