## Hint 1

Detective work first: which words does the model give the largest weights? The agent names will be among them. Where in the pipeline can you remove the signature so that it is removed at **fit** time and at **predict** time, without any separate step the caller must remember?

## Hint 2

```text
strip_signature = re.sub(r"handled by agent_\w+", "", text, flags=re.I).strip()
TfidfVectorizer(preprocessor=lambda t: strip_signature(t).lower())     (use a named function, not a lambda, if you want to pickle it)
make_pipeline(vectoriser, LogisticRegression(max_iter=2000)).fit(texts, labels)
```
