## Walk-through

`StandardScaler`, `SimpleImputer`, `PCA`, `ColumnTransformer` are transformers: `False True True`. `Ridge` and `LogisticRegression` are models: `True False False`. `KMeans` is both (predict = nearest cluster, transform = distances to centres): `True True True`. The pipeline ends in `Ridge`, so it has `predict` but its `transform` and `fit_transform` are not available.

## The lesson

A transformer changes the table, a model turns it into predictions. A pipeline copies the abilities of its last step; that is why the preprocessing steps can sit in front of any model.
