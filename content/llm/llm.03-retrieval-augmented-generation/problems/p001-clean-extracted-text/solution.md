## Approach

Undo what the PDF layout did to the text, without destroying the structure you will need later: sentence ends and paragraph breaks are kept because the chunkers (problems p014 to p016) cut on them.

## Code

```python
import re

def clean_text(raw: str) -> str:
    """Repair typical PDF extraction damage: hyphenated line breaks, hard line wraps, runs of spaces."""
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", raw)                 # wa-\nterproof -> waterproof
    text = re.sub(r"(?<![.!?:\n])\n(?!\n)", " ", text)           # a line break in the middle of a sentence -> space
    return re.sub(r"[ \t]+", " ", text).strip()
```

## Cost

`O(len(raw))`.

## Another way

Real extractors also produce ligatures (`ﬁ` for `fi`), odd quotes and invisible characters; `unicodedata.normalize("NFKC", text)` fixes many of them. Keep the cleaner small and tested: every rule can also damage good text (the first rule turns `self-\ncontained` into `selfcontained`).
