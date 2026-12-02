## Approach

If the words `refund`, `card`, `invoice` and `receipt` occur together in many documents, one singular direction has large weights on all four. A probe made of two of them and a probe made of the other two both project strongly on that direction, so after normalisation they point the same way. TF-IDF cannot do this: it only sees shared words.

## Code

```python
import numpy as np
from sklearn.decomposition import TruncatedSVD


def lsa(X, k, seed=0):
    Z = TruncatedSVD(n_components=k, random_state=seed).fit_transform(X)
    norms = np.linalg.norm(Z, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return Z / norms
```

## Cost

A randomised SVD, about `O(nnz · k)` per iteration.

## Another way

The chapter's LSA of the 2,400 tickets: `k = 2` keeps 3.8% of the variance and clusters badly (adjusted Rand 0.383); `k = 4` keeps 10.3% and recovers the four categories (0.843). LSA is useful for compression, for similarity that survives different wording, and for visualisation (with the cautions of ds.06 section 12). Embeddings and
transformers (section 7.3) do the same job with learned meaning, at a much higher cost.
