## Hint 1

What does the model need from an error message to fix its next call? Print `exc.errors()` for a bad call in a Python shell: which keys hold the field name and the explanation? Why would `str(exc)` be a poor message?

## Hint 2

```text
if args is not a dict: return None, prefix + "the arguments must be an object"
problems = [f"{name}: unknown argument (allowed: ...)" for name in sorted(args keys not in model_fields)]
try params = spec.params.model_validate(args)
except ValidationError as exc: for e in exc.errors(): problems.append(".".join(loc) + ": " + e["msg"])
return (None, prefix + "; ".join(problems)) if problems else (params, None)
```
