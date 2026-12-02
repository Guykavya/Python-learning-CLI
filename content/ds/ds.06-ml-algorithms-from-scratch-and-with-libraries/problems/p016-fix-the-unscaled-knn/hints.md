## Hint 1

Two questions: which object should own the scaling so that it is refitted inside every fold? And which data may `k` be chosen on?

## Hint 2

```text
pipe = make_pipeline(scaler_cls(), KNeighborsClassifier())
search = GridSearchCV(pipe, {"kneighborsclassifier__n_neighbors": [1, 3, 5, 9, 15, 25]}, cv=5).fit(X_train, y_train)
model = search.best_estimator_
return model, model.score(X_test, y_test)
```
