## What was wrong

1. Without scaling, a difference of 1,000 in income outweighs the whole age range squared many times over, so the "nearest" customers
   are simply those with a similar income, which says nothing about the label. Accuracy is close to a coin flip.
2. Choosing `k` on the test set turns the test set into a validation set: the reported number is the **best of six**, optimistic, and
   nothing is left to estimate the real performance.

## Code

```python
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train_knn(X_train, y_train, X_test, y_test, scaler_cls=StandardScaler):
    pipe = make_pipeline(scaler_cls(), KNeighborsClassifier())
    search = GridSearchCV(pipe, {"kneighborsclassifier__n_neighbors": [1, 3, 5, 9, 15, 25]}, cv=5).fit(X_train, y_train)
    model = search.best_estimator_
    return model, float(model.score(X_test, y_test))
```

## Cost

6 values of `k` × 5 folds + 1 refit.

## Another way

Drop the useless `income` column: k-NN cannot learn to ignore a feature, so irrelevant columns always add noise to the distances, even after
scaling. Feature selection (or a model that weights features, such as logistic regression) helps k-NN more than any choice of `k`.
