## Approach

`json.loads` is strict on purpose; the leniency lives **around** it: remove the decoration, find exactly one object by matching braces like a tiny lexer, and let `json.loads` judge the object itself. Every failure has its own message, because these messages go into logs and into the repair prompt of p021.

## Code

```python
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
```

## Cost

`O(len(text))`.

## Another way

Provider features for structured output (a JSON mode or a schema-constrained decoder) remove most of these failures; you still validate the result. The chapter's gallery: a fenced reply with chatter is accepted, a trailing comma fails at the parse layer, a reply cut off at `max_tokens` is reported as "not closed".
