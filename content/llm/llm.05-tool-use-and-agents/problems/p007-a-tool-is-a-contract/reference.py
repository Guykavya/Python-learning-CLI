from pydantic import ValidationError


def validate_args(spec, args):
    """Return (params, None) when the model's arguments are valid, else (None, a short message the model can act on)."""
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
