## Hint 1

What would a capable model do with `i<zero-width>gnore`? It reads `ignore`. So your scanner must look at the text **after** the same clean-up, not before. Which clean-up steps does the statement list, and in which order do they have to run so that base64 is not damaged?

## Hint 2

Two views of the text are enough: the normalised text, and the normalised text of every decoded base64 run. Base64 decoding needs the **original case**, so take the runs from the text after steps 1 and 2 (NFKC, zero-width), not after lower-casing. Padding: `base64.b64decode` needs the length to be a multiple of 4; add `=` as needed. Decoding errors are `ValueError`s.

## Hint 3

```text
clean(text)      = NFKC(text) without zero-width characters
normalise(text)  = " ".join(clean(text).lower().split())
views = [normalise(text)]
for blob in regex 16+ base64 characters in clean(text):
    try: decoded = b64decode(blob + padding).decode("utf-8")
    except ValueError: continue
    views.append(normalise(decoded))
return [name for name, pattern in PATTERNS.items() if any(re.search(pattern, v) for v in views)]
```
