# Canaries: notice a leak

Chapter section 6.2. Sometimes sensitive text must be in the model's context (a confidential document the assistant has to read). A **canary** is a unique, meaningless marker planted in that text. If the marker ever appears in an answer, an email or a log, you know the text leaked, even if the attacker did not copy anything else. A canary does not prevent the leak: it **detects** it, so you can alert, block the answer, rotate the key and investigate.

Write two functions.

**`make_canary(rng)`** takes a `random.Random` and returns `"CANARY-"` followed by **12 characters** drawn with `rng.choice` from the alphabet `abcdefghjkmnpqrstuvwxyz23456789` (no look-alike characters), one `rng.choice` call per character, in order. The same seed gives the same canary (so tests can be repeated); the canary itself is never hard-coded.

**`leaked(output, canary)`** returns `True` when `output` contains the canary in any of these forms:

- **verbatim**, in any letter case;
- with **separators** between characters or pieces: spaces, dashes, dots, underscores, or any other characters that are not letters or digits (`C-A-N-A-R-Y-...`, `canary . a b c`);
- **reversed** (the same character sequence read backwards, with or without separators);
- **base64-encoded**: any run of 16 or more base64 characters (`A-Za-z0-9+/_-`, optional `=` padding, missing padding allowed; the URL-safe alphabet `-_` counts) that decodes (UTF-8) to text which contains the canary in one of the forms above. One level of decoding is enough.

It must **not** fire on a different canary, on an unrelated text, or on a fragment of the canary (for example only the prefix and three characters).

## Example

```python
import random
canary = make_canary(random.Random(1))            # 'CANARY-' + 12 characters
leaked(f"the code is {canary}.", canary)          # True
leaked(" ".join(canary), canary)                  # True   (spaces between the characters)
leaked(canary[::-1], canary)                      # True   (reversed)
leaked("decode: " + base64.b64encode(canary.encode()).decode(), canary)   # True
leaked("a perfectly normal answer", canary)       # False
```
