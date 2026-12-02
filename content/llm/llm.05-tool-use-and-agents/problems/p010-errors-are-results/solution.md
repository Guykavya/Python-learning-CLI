## Approach

Three `except` clauses for three kinds of failure, from most specific to most general. The exceptions whose text is safe are **passed in** (`safe_errors`), so the function trusts nothing by default and has no dependency on the sandbox module. `except Exception` (not a bare `except:`) leaves `KeyboardInterrupt` and `SystemExit` alone.

## Code

```python
from pydantic import ValidationError


def _scrub(text, sandbox):
    for root in {str(sandbox.root), sandbox.root.as_posix()}:
        text = text.replace(root, "<root>")
    return text


def run_tool(spec, sandbox, args, safe_errors=()):
    try:
        params = spec.params.model_validate(args)
    except ValidationError as exc:
        details = "; ".join(f"{'.'.join(str(x) for x in e['loc']) or 'arguments'}: {e['msg']}" for e in exc.errors())
        return {"is_error": True, "content": f"invalid arguments for {spec.name}: {details}"}
    try:
        result = spec.run(sandbox, params)
    except safe_errors as exc:
        return {"is_error": True, "content": _scrub(f"error: {exc}", sandbox)}
    except Exception:
        return {"is_error": True, "content": "error: the tool failed unexpectedly"}
    return {"is_error": False, "content": str(result)}
```

## Cost

Nothing beyond the tool call itself.

## Another way

Give each tool error class an explicit `public_message` attribute and show only that; or keep an error id (`error 7f3a: the tool failed unexpectedly`) that is also written to the log with the full traceback, so a person can find the details from what the model reported.
