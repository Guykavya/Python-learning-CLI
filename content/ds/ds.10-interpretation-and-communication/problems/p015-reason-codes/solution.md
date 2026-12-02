## Approach

Reason codes are a **filter** on the Shapley values: the largest risk-increasing contributions, restricted to features that may be named and have approved wording. The filtering is a policy decision made outside the model; the code only has to apply it faithfully.

## Code

```python
import numpy as np


def reason_codes(phi, names, texts, forbidden=(), k=3):
    phi = np.asarray(phi, dtype=float)
    out = []
    for i in np.argsort(-phi, kind="stable"):
        if phi[i] <= 0:
            break
        if names[i] in forbidden or names[i] not in texts:
            continue
        out.append((names[i], texts[names[i]], float(phi[i])))
        if len(out) == k:
            break
    return out
```

## Cost

`O(d log d)`.

## Another way

Never list a reason whose contribution is not positive just to fill `k`. And remember that dropping a sensitive column from a model does **not** stop proxies from carrying its information (chapter section 10.3: region is related to income), so the check for fairness is the group table of problem p019, not the reason list.
