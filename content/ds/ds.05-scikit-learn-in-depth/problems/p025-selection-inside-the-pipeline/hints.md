## Hint 1

Selection looks at the target `y` to rank the columns. Which of the three steps must therefore never be fitted outside the cross-validation loop?

## Hint 2

```text
make_pipeline(StandardScaler(), SelectKBest(score_func, k=k), Ridge())
```
