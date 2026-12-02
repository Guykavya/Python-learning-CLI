## Approach

Think of the scanner as "read the text the way the model would, then look for the phrases". Normalisation turns every cheap disguise (zero-width characters, full-width letters, odd case, extra whitespace) into the plain phrase; decoding base64 runs reads the next disguise. The only subtle step is the **order**: base64 is case-sensitive, so runs are found in the text before it is lower-cased, and the decoded text is then normalised on its own.

## Code

```python
import base64, re, unicodedata

ZERO_WIDTH = dict.fromkeys(ord(c) for c in "\u200b\u200c\u200d\u2060\ufeff")
BLOB = re.compile(r"[A-Za-z0-9+/]{16,}={0,2}")

def _clean(text):
    return unicodedata.normalize("NFKC", text).translate(ZERO_WIDTH)

def _normalise(text):
    return " ".join(_clean(text).lower().split())

def _decoded_runs(text):
    for blob in BLOB.findall(_clean(text)):
        body = blob.rstrip("=")
        try:
            yield base64.b64decode(body + "=" * (-len(body) % 4), validate=True).decode("utf-8")
        except ValueError:
            continue

def scan_for_injection(text):
    views = [_normalise(text)] + [_normalise(d) for d in _decoded_runs(text)]
    return [name for name, pattern in PATTERNS.items() if any(re.search(pattern, v) for v in views)]
```

## Cost

One pass of normalisation per view, plus one regex search per pattern and view: linear in the length of the text. Decoding is one level deep, so a malicious text cannot make the scanner loop.

## Another way

Run the model's own reader on the text (the chapter's `instructions_in`) and block when it finds anything: it reads more disguises, but it is a copy of the model's weaknesses and must be kept in sync with it. Or treat a scanner hit as a **risk flag** that tightens other controls (no outbound tools for this request) instead of refusing outright, which keeps false alarms cheap (section 3.4).
