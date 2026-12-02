## Approach

A linear classifier's score is `intercept + Σ weight · tfidf`; a large positive weight means "this word argues for the class". The binary case stores only the positive class's weights, because the other class's score is their negative.

## Code

```python
import numpy as np


def top_words(pipe, k=6):
    names = np.asarray(pipe[0].get_feature_names_out())
    clf = pipe[-1]
    coef = np.atleast_2d(clf.coef_)
    if coef.shape[0] == 1 and len(clf.classes_) == 2:
        coef = np.vstack([-coef[0], coef[0]])
    return {cls: [str(w) for w in names[np.argsort(-coef[i], kind="stable")[:k]]] for i, cls in enumerate(clf.classes_)}
```

## Cost

`O(classes × features)`.

## Another way

Also print the most **negative** weights ("words that argue against the class") and the weights of suspicious tokens. In the chapter's shortcut model the agent names were the top word of every class: a domain expert would see at once that "that is not what a billing ticket is about".
