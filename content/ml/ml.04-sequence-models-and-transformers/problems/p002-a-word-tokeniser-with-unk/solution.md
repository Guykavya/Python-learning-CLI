## Approach

Count, filter by frequency, sort into a deterministic order, and reserve ids 0 and 1. Encoding is a dictionary lookup with `<unk>` as
the default. The unknown rate is simply how many ids are `1`.

## Code

```python

import collections
import re

word_re = re.compile(r"[A-Za-z_]+|\d+|[^\sA-Za-z_\d]")


class WordTokenizer:
    PAD, UNK = "<pad>", "<unk>"

    def __init__(self, text, min_freq=1):
        counts = collections.Counter(word_re.findall(text))
        kept = sorted((w for w, c in counts.items() if c >= min_freq), key=lambda w: (-counts[w], w))
        self.itos = [self.PAD, self.UNK] + kept
        self.stoi = {w: i for i, w in enumerate(self.itos)}

    def __len__(self):
        return len(self.itos)

    def encode(self, s):
        return [self.stoi.get(w, 1) for w in word_re.findall(s)]

    def decode(self, ids):
        return " ".join(self.itos[i] for i in ids)

    def unk_rate(self, s):
        ids = self.encode(s)
        return sum(i == 1 for i in ids) / len(ids) if ids else 0.0
```

## Complexity

Building: O(n) to count the n tokens plus O(u log u) to sort the u distinct ones. `encode` and `unk_rate`: O(len(s)).

## Another way

Sorting by frequency is a convention, not a necessity (any fixed order works), but it puts frequent words at small ids, which some
compression and "adaptive softmax" tricks exploit. The chapter's measurement in 1.3 shows the real lesson: even with the full training
vocabulary about 3.8% of new tokens were unknown, and those are often the informative ones (`RuntimeError`, `BaseException`). Subwords
(BPE, the next problems) remove `<unk>` altogether.
