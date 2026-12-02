# Which object is it?

Chapter section 1. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

objects = {
    "scaler": StandardScaler(),
    "imputer": SimpleImputer(),
    "ridge": Ridge(),
    "logit": LogisticRegression(),
    "kmeans": KMeans(n_clusters=2),
    "pca": PCA(n_components=1),
    "pipe": make_pipeline(StandardScaler(), Ridge()),
    "columns": ColumnTransformer([("s", StandardScaler(), [0])]),
}
for name, obj in objects.items():
    print(name, hasattr(obj, "predict"), hasattr(obj, "transform"), hasattr(obj, "fit_transform"))
```

The three flags are `predict`, `transform`, `fit_transform`. Reminders: a **model** predicts, a **transformer** transforms, `KMeans` can do both (it assigns clusters and measures distances to the centres), and a `Pipeline` only offers the methods its **last step** offers.

## Example

`("scaler", ...)` would print `scaler False True True`: a scaler transforms but does not predict.

## After you answer

- Why can you call `pipe.predict` but not `pipe.transform`? Which object decides?
