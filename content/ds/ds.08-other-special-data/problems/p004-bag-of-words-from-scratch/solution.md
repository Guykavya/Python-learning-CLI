## Approach

Counting is a dictionary per document; the sparse matrix stores only the non-zero counts, which for short texts is about 1.5% of all cells (the chapter's 2,400 tickets: a 42 times smaller matrix). Sorting the vocabulary is what makes the columns agree with scikit-learn's.

## Code

```python
import re

import numpy as np
from scipy import sparse

_PATTERN = re.compile(r"(?u)\b\w\w+\b")


def bow_scratch(docs):
    docs = list(docs)
    tokens = [_PATTERN.findall(d.lower()) for d in docs]
    vocab = sorted({t for ts in tokens for t in ts})
    index = {w: j for j, w in enumerate(vocab)}
    rows, cols, vals = [], [], []
    for i, ts in enumerate(tokens):
        counts = {}
        for t in ts:
            counts[t] = counts.get(t, 0) + 1
        for t, c in counts.items():
            rows.append(i)
            cols.append(index[t])
            vals.append(c)
    X = sparse.csr_matrix((vals, (rows, cols)), shape=(len(docs), len(vocab)), dtype=np.int64)
    return vocab, X
```

## Cost

`O(total number of tokens)` plus the sort of the vocabulary.

## Another way

`CountVectorizer(vocabulary=[...])` fixes the vocabulary in advance, which is useful in production: the columns can never change under you.
