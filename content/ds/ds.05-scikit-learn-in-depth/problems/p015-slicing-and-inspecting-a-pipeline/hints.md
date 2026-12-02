## Hint 1

What does `pipe[:-1]` give you? Which method of a fitted transformer lists its output columns?

## Hint 2

```text
return list(pipe[:-1].get_feature_names_out())
```
