## Hint 1

How does `get_params()` name a parameter that belongs to a step inside a pipeline?

## Hint 2

```text
pipe.set_params(ridge__alpha=value)      # keyword name = step name + "__" + parameter name
return pipe
```
