## Approach

Text matrices are wide and sparse, a setting where linear models and Naive Bayes are the usual first choices. The pipeline form keeps every learned thing (vocabulary, idf, weights) inside the cross-validation fold.

## Code

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline


def ticket_classifier():
    return make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=2000))
```

## Cost

Fitting on 1,200 tickets takes a fraction of a second.

## Another way

The chapter's comparison (1,800 development tickets): Naive Bayes 0.943, logistic regression 0.935, linear SVM 0.936, SGD 0.927, random forest on counts 0.921 (and 20 times slower). Differences of about 0.01 are within the fold standard deviation: the three linear models are tied.
