import json


def parse_sse(lines):
    out = []
    for line in list(lines):
        if line.startswith("data:"):
            out.append(("message", json.loads(line[5:])))
    return out
