import json
import re

FENCE = "`" * 3                      # the three backticks of a markdown code fence, built here so this file shows well in a book


class ParseError(ValueError):
    pass


def parse_json_lenient(text: str) -> dict:
    """Find the JSON object in a reply, even if the model added a sentence or a markdown code fence around it."""
    stripped = re.sub(FENCE + r"(?:json)?", "", text).strip()
    start = stripped.find("{")
    if start == -1:
        raise ParseError("no JSON object found in the reply")
    depth, in_string, escaped = 0, False, False
    for i in range(start, len(stripped)):                       # find the matching closing brace
        ch = stripped[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(stripped[start:i + 1])
                except json.JSONDecodeError as exc:
                    raise ParseError(f"invalid JSON: {exc.msg} at position {exc.pos}") from None
    raise ParseError("the JSON object is not closed (the reply looks cut off)")
