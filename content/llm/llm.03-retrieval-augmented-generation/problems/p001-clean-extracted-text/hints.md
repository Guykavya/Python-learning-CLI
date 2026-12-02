## Hint 1

Three `re.sub` calls. The second one is the subtle one: it needs a **lookbehind** (what comes before the newline) and a **lookahead** (what comes after) so that only the newlines in the middle of a sentence change.

## Hint 2

```text
text = re.sub(r"(\w)-\n(\w)", r"\1\2", raw)
text = re.sub(r"(?<![.!?:\n])\n(?!\n)", " ", text)
return re.sub(r"[ \t]+", " ", text).strip()
```
