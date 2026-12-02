## Approach

Sentence splitting by rule is never perfect; the trick is to make the common errors rare and the rule easy to read. Splitting first and then repairing known false cuts keeps both steps simple and testable.

## Code

```python
import re

ABBREVIATIONS = {"e.g.", "i.e.", "etc.", "Dr.", "Mr.", "Mrs.", "Ms.", "vs.", "No."}


def split_sentences(text):
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$-])", text.strip()) if p.strip()]
    out = []
    for p in parts:
        if out and out[-1].split()[-1] in ABBREVIATIONS:
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    return out
```

## Cost

`O(len(text))`.

## Another way

Libraries such as NLTK's Punkt or spaCy learn abbreviations from data. For a small, controlled library, a short abbreviation list is enough; add to it when you see a bad cut in the logs.
