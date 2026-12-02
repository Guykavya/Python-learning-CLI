## Hint 1

In a pipeline, a parameter of a step is written `stepname__parameter`. Which names must you give the two steps so that the keys of the grid read `tfidf__ngram_range` and `clf__C`?

## Hint 2

```text
pipe = Pipeline([("tfidf", TfidfVectorizer()), ("clf", LogisticRegression(max_iter=2000))])
GridSearchCV(pipe, {"tfidf__ngram_range": [...], "clf__C": [...]}, cv=StratifiedKFold(3, shuffle=True, random_state=0), scoring="accuracy").fit(X, y)
```
