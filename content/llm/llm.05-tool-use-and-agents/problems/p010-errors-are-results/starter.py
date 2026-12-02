from pydantic import ValidationError


def run_tool(spec, sandbox, args, safe_errors=()):
    # TODO: validate, run, and turn every ordinary failure into {"is_error": True, "content": ...}
    params = spec.params.model_validate(args)
    return {"is_error": False, "content": str(spec.run(sandbox, params))}
