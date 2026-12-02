## Hint 1

Start with the two branches that are always there, then add branches with `if` statements. Which argument of `ColumnTransformer` decides the form of the output?

## Hint 2

```text
parts = [num_branch, low_branch]
parts.append(model_te if target_encode else model_ohe)
if age: parts.append(age_branch)
if text: parts.append(("text", TfidfVectorizer(...), "description"))      # a NAME, not a list
if poly: parts.append(poly_branch)
return ColumnTransformer(parts, remainder="drop", sparse_threshold=0)
```
