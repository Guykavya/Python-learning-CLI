## Approach

The score is linear in the features, so splitting it per word needs no approximation. This is the strongest argument for a linear text model: you can read its reasoning word by word, and you can check that the reading is right (the sum equals the decision function).

## Code

```python
import numpy as np


def explain(pipe, text, k=5):
    vec, clf = pipe[0], pipe[-1]
    x = vec.transform([text]).tocsr()
    names = vec.get_feature_names_out()
    coefs, inters = np.atleast_2d(clf.coef_), np.atleast_1d(clf.intercept_)
    if coefs.shape[0] == 1 and len(clf.classes_) == 2:
        coefs, inters = np.vstack([-coefs[0], coefs[0]]), np.array([-inters[0], inters[0]])
    scores = inters + np.asarray(x @ coefs.T).ravel()
    best = int(np.argmax(scores))
    contrib = {str(names[j]): float(v * coefs[best][j]) for j, v in zip(x.indices, x.data)}
    top = sorted(contrib.items(), key=lambda kv: -kv[1])[:k]
    return {"predicted": clf.classes_[best], "score": float(scores[best]), "intercept": float(inters[best]),
            "contributions": contrib, "top": top}
```

## Cost

`O(words in the text)` after one transform.

## Another way

For models that are not linear (trees, neural networks) explanations are approximations (LIME, SHAP: not installed here). The chapter's use: take the three most confident **wrong** predictions and see which words misled the model (try-it 6.8).
