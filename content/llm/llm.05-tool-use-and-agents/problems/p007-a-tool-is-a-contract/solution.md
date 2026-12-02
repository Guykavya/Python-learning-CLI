## Approach

The Pydantic model is the **contract**: the same class produces the JSON Schema the model is shown (`model_json_schema()`) and the validation applied to its answer, so the two cannot drift. Unknown fields are checked by hand against `model_fields` (Pydantic ignores extras by default), and every error is reported at once, so one repair round fixes them all.

## Code

```python
from pydantic import ValidationError


def validate_args(spec, args):
    if not isinstance(args, dict):
        return None, f"invalid arguments for {spec.name}: the arguments must be an object with named fields"
    problems = []
    allowed = sorted(spec.params.model_fields)
    for name in sorted(set(args) - set(allowed)):
        problems.append(f"{name}: unknown argument (allowed: {', '.join(allowed)})")
    try:
        params = spec.params.model_validate(args)
    except ValidationError as exc:
        params = None
        for e in exc.errors():
            where = ".".join(str(x) for x in e["loc"]) or "arguments"
            problems.append(f"{where}: {e['msg']}")
    if problems:
        return None, f"invalid arguments for {spec.name}: " + "; ".join(problems)
    return params, None
```

## Cost

`O(number of arguments)` plus Pydantic's validation.

## Another way

Declare the strictness in the model itself: `model_config = ConfigDict(extra="forbid")` makes Pydantic report `force: Extra inputs are not permitted`. That is cleaner when you own every parameter model; the hand check above works for any model you are given.
