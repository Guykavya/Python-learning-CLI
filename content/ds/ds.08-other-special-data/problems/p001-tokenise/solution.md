## Approach

`\w\w+` means one word character followed by at least one more: so a token has at least two characters. `\b` anchors it at word boundaries, so `can't` is split at the apostrophe into `can` and `t`, and `t` is too short to keep.

## Code

```python
import re

_PATTERN = re.compile(r"(?u)\b\w\w+\b")


def tokenize(text):
    return _PATTERN.findall(text.lower())
```

## Cost

`O(len(text))`.

## Another way

Better tokenisers keep contractions, emoticons or hashtags. The default drops `n't`-style pieces, which **changes meaning** for sentiment ("isn't good" becomes `isn`, `good`): section 6 of the chapter shows the price and the fix (bigrams).
