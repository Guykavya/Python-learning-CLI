## Approach

If `freq ≈ C / rank`, then `log(freq) = log C − log(rank)`: a line of slope −1. Fitting the top words only avoids the long, noisy tail where counts are 1 and 2 (the integer counts form steps).

## Code

```python
import re
from collections import Counter

import numpy as np

_PATTERN = re.compile(r"(?u)\b\w\w+\b")


def zipf_slope(docs, top=200):
    counts = Counter(t for d in docs for t in _PATTERN.findall(d.lower()))
    freq = np.array(sorted(counts.values(), reverse=True)[:top], dtype=float)
    rank = np.arange(1, len(freq) + 1)
    return float(np.polyfit(np.log(rank), np.log(freq), 1)[0])
```

## Cost

`O(tokens + V log V)`.

## Another way

Real corpora have slopes near −1 over many orders of magnitude; the chapter's synthetic tickets are not natural language (their typos make a long tail of 1-3 occurrence words, and their class vocabularies are flat), so measuring a slope on synthetic text only tells you how
Zipf-like **that generator** is. The practical consequence of the heavy tail: `min_df` removes the one-off words (mostly typos), and the common words carry little information (the job of TF-IDF).
