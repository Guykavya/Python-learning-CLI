## Hint 1

`make_pipeline(step1, step2)` chains a transformer and a model. Which text vectoriser gives TF-IDF weights directly from raw strings, and why is it important that it is a step of the pipeline and not applied to all the texts beforehand?

## Hint 2

```text
return make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=2000))
```
