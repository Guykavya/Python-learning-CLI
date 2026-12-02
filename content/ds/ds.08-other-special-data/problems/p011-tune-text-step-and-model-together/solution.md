## Approach

Because the vectoriser is a step of the pipeline, every candidate is refitted from scratch on each training fold (the vocabulary and idf included), so the validation fold stays untouched.

## Code

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline


def tune_text(X, y):
    pipe = Pipeline([("tfidf", TfidfVectorizer()), ("clf", LogisticRegression(max_iter=2000))])
    grid = {"tfidf__ngram_range": [(1, 1), (1, 2)], "clf__C": [0.3, 1, 3, 10]}
    cv = StratifiedKFold(3, shuffle=True, random_state=0)
    return GridSearchCV(pipe, grid, cv=cv, scoring="accuracy", refit=True).fit(X, y)
```

## Cost

`8 candidates × 3 folds + 1 refit = 25` fits.

## Another way

The chapter's larger grid (n-gram range, `min_df`, sublinear tf, `C`) found a best of 0.9378 against 0.935 for the untuned pipeline, less than one fold standard deviation: on easy text a sensible default is already close to the best. Tuning matters more when the data are small or the classes hard to separate.
