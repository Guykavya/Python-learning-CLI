## Approach

A pipeline step is refitted on each fold's training rows, so the components never see validation rows. The measurement is honest: k-NN on
the 64 clean, same-scale pixels does best with all of them; PCA with 20 components **matches** it within a percent.

## Code

```python
from sklearn.decomposition import PCA
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def pca_pipeline(k, pca_cls=PCA):
    return make_pipeline(StandardScaler(), pca_cls(n_components=k), KNeighborsClassifier(5))
```

## What PCA bought

Compression: a third of the columns for under 1% of accuracy, so smaller models and faster distance computations. PCA earns accuracy when
there are hundreds of noisy, correlated columns (the curse of dimensionality hurts k-NN, p017). It can also **hurt**: PCA never looks at `y`,
so a low-variance direction that carries the signal can be thrown away (chapter section 11.5).

## Another way

Tune `k` with `GridSearchCV(pipe, {"pca__n_components": [5, 10, 20, 40]})`; the chapter's table shows 5 → 0.83, 10 → 0.89, 20 → 0.94,
40 → 0.94, 64 → 0.94.
