# Why must custom classes live in a module?

Chapter section 12.2. Your colleague trained a pipeline that contains a custom transformer `CarAge`, which they wrote in a notebook cell. They saved it with `joblib.dump`. The API developer cannot load the file:

```text
AttributeError: Can't get attribute 'CarAge' on <module '__main__'>
```

Write an explanation (about 150-250 words) in `answer.md`. Cover:

1. what `pickle` actually stores for an object of a **custom class** (and what it does **not** store);
2. why the error mentions `__main__`, and what the API process must have to load the file;
3. the fix, in two or three sentences (where the class must live, and how both sides import it);
4. one other thing that must match between the training environment and the serving environment (the section 12 sidecar metadata is a hint).

## After you answer

Compare with the model answer and tick the checklist.
