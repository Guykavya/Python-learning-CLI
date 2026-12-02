## Hint 1

Walk through the pieces one at a time and keep a counter of how many more words are still "inside" a negation. Three things can happen to a piece: it is punctuation (reset, drop), it is a word inside a negation (prefix it), or it is a normal word. When do you start a new negation?

## Hint 2

```text
for w in findall(r"[a-z0-9']+|[.,;:!?]", text.lower()):
    if w is punctuation: left = 0; continue
    output ("not_" + w) if left > 0 (and left -= 1) else w
    if w in ("not", "never"): left = scope
return " ".join(output)
```
