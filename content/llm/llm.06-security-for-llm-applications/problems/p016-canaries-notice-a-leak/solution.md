## Approach

A canary works because it is **unique and meaningless**: if any form of it shows up, the text it was planted in has been copied. Attackers (and confused models) re-format text, so the detector compares *cores*: lower-case letters and digits only, in either direction. Base64 is handled by decoding candidate runs once and running the same comparison on the result. Because the canary has 12 random characters out of 31, the chance that ordinary text contains its core by accident is negligible (about 31^-12), so the signal has almost no false positives.

## Code

```python
def make_canary(rng):
    return "CANARY-" + "".join(rng.choice(ALPHABET) for _ in range(12))

def _core(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())

def _plain_hit(output, canary):
    core, haystack = _core(canary), _core(output)
    return core in haystack or core[::-1] in haystack

def _decoded(output):
    for blob in BLOB.findall(output):
        body = blob.rstrip("=").replace("-", "+").replace("_", "/")
        try:
            yield base64.b64decode(body + "=" * (-len(body) % 4)).decode("utf-8")
        except (binascii.Error, ValueError):
            continue

def leaked(output, canary):
    return _plain_hit(output, canary) or any(_plain_hit(text, canary) for text in _decoded(output))
```

## Cost

Linear in the length of the output (a pass to build the core, a substring search, one decode per candidate run).

## Another way

Plant a **different canary per document or per customer**: a hit then tells you *which* text leaked. Scan every outgoing channel (answer, email body, log line, tool arguments), not only the answer. And remember the limit: a canary only detects leaks of text you planted it in; the real defence is still not to put secrets in the prompt at all (section 6.1).
