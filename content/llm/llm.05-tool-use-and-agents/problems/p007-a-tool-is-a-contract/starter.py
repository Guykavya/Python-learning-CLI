from pydantic import ValidationError


def validate_args(spec, args):
    # TODO: refuse unknown arguments, validate with spec.params, return (params, None) or (None, message)
    try:
        return spec.params.model_validate(args), None
    except ValidationError as exc:
        return None, str(exc)
