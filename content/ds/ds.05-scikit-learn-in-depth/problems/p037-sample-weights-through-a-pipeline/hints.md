## Hint 1

How does a pipeline know which of its steps should receive an extra argument of `fit`? Look at how parameters of steps are named.

## Hint 2

```text
pipe.fit(X, y, ridge__sample_weight=w)
return pipe
```
