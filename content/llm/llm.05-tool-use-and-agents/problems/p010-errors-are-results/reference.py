from pydantic import ValidationError


def _scrub(text, sandbox):
    for root in {str(sandbox.root), sandbox.root.as_posix()}:
        text = text.replace(root, "<root>")
    return text


def run_tool(spec, sandbox, args, safe_errors=()):
    """Run one tool call. Never raises for an ordinary failure: every outcome is a result the model can read."""
    try:
        params = spec.params.model_validate(args)
    except ValidationError as exc:
        details = "; ".join(f"{'.'.join(str(x) for x in e['loc']) or 'arguments'}: {e['msg']}" for e in exc.errors())
        return {"is_error": True, "content": f"invalid arguments for {spec.name}: {details}"}
    try:
        result = spec.run(sandbox, params)
    except safe_errors as exc:                      # errors written to be shown (SandboxError): still scrub the real folder
        return {"is_error": True, "content": _scrub(f"error: {exc}", sandbox)}
    except Exception:                               # a bug or an OS error: details go to the log, never to the model
        return {"is_error": True, "content": "error: the tool failed unexpectedly"}
    return {"is_error": False, "content": str(result)}
