## What was wrong

The agent's name correlates with the category in the development period (90%) but not in deployment (25% = chance), and it is the **strongest feature of every class** (coefficients of 5-6 against 2-2.5 for the real keywords). Cross-validation inside the development data cannot see the problem, because the shortcut is present in every fold.

## Code

```python
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline


def strip_signature(text):
    return re.sub(r"handled by agent_\w+", "", text, flags=re.I).strip()


def _clean(text):
    return strip_signature(text).lower()


def train_classifier(texts, labels):
    return make_pipeline(TfidfVectorizer(preprocessor=_clean), LogisticRegression(max_iter=2000)).fit(texts, labels)
```

## Cost

The same as before; the regular expression is cheap.

## Another way

Remove the signature at the data-collection step, which is the real fix. A custom `preprocessor` is the quick one. Notice that cross-validation **falls** after the fix (0.98 to 0.936): the lower number is the honest one. Whenever a text model looks too good, read its top features before anything else.
