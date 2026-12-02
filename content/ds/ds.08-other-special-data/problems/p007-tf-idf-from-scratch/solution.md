## Approach

TF-IDF is three steps: damp the counts (optionally), weight the columns by rarity, normalise the rows. In a CSR matrix the non-zero counts are the array `X.data`, so a function of the counts applies to it directly and the zeros stay zeros.

## Code

```python
import numpy as np
from scipy import sparse


def tfidf_scratch(count_matrix, smooth=True, sublinear=False):
    X = sparse.csr_matrix(count_matrix, dtype=float, copy=True)
    N = X.shape[0]
    df = np.asarray((X > 0).sum(axis=0)).ravel()
    idf = np.log((1 + N) / (1 + df)) + 1 if smooth else np.log(N / df) + 1
    if sublinear:
        X.data = 1 + np.log(X.data)
    X = X.multiply(idf).tocsr()
    norms = np.sqrt(np.asarray(X.multiply(X).sum(axis=1)).ravel())
    norms[norms == 0] = 1.0
    return (sparse.diags(1 / norms) @ X).tocsr(), idf
```

## Cost

`O(nnz)`: everything works on the non-zero entries.

## Another way

`TfidfTransformer` is this function; `TfidfVectorizer` = `CountVectorizer` + `TfidfTransformer`. The chapter's "which weighting when" table: `sublinear_tf` for long documents, `use_idf=False` for short texts where presence is enough, L2 normalisation to remove the effect of document length.
