# Slicing and inspecting a pipeline

Chapter section 11. After preprocessing, columns have no names any more, only positions. A fitted `ColumnTransformer` remembers them: `get_feature_names_out()`.

Write `feature_names(pipe)` for a **fitted** pipeline whose last step is the model and everything before it is preprocessing. Return the list of output column names of the preprocessing part. Use slicing: `pipe[:-1]` is a pipeline of all steps but the last.

## Example

```text
feature_names(fitted_pipe)   ->  ["num__year", "num__owners", "cat__fuel_diesel", "cat__fuel_electric", ...]
```

The names have the branch name as a prefix (`num__`, `cat__`).
