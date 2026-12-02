## Hint 1

Sort failures into three kinds: the **arguments** were wrong (the model can fix them), the **request** was refused or impossible (a sandbox error, written for the model), and the **tool itself** broke (a bug: the model can do nothing useful with the details, and they may leak). Which `except` clause catches each, and in which order must they appear?

## Hint 2

```text
try params = spec.params.model_validate(args)
except ValidationError as exc: return error("invalid arguments for NAME: " + "; ".join(field: msg ...))
try result = spec.run(sandbox, params)
except safe_errors as exc: return error(scrub("error: " + str(exc)))
except Exception: return error("error: the tool failed unexpectedly")
return {"is_error": False, "content": str(result)}
```
`except ()` (an empty tuple) catches nothing, which is exactly the default you want.
