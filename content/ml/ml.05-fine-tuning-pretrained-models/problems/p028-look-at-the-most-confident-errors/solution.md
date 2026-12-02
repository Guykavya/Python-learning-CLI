## Approach

Compute predictions and confidences, keep the wrong ones, sort by (−confidence, index), cut at `k`, and convert NumPy scalars to
Python types so the result prints and serialises cleanly.

## Code

```python
import numpy as np


def top_errors(texts, probs, y, k):
    probs, y = np.asarray(probs), np.asarray(y)
    pred, conf = probs.argmax(1), probs.max(1)
    wrong = np.where(pred != y)[0].tolist()
    order = sorted(wrong, key=lambda i: (-conf[i], i))[:k]
    return [{"index": int(i), "text": texts[i], "label": int(y[i]), "pred": int(pred[i]), "confidence": float(conf[i])}
            for i in order]
```

## Complexity

`O(n + e log e)` for `e` errors.

## Another way

`np.lexsort((idx, -conf_wrong))` sorts by several keys in NumPy. After reading the errors, compute accuracy on **slices** (with
negation, by length, chapter 7.4), always with the slice size, because small slices are noisy.
