import re


def lookup(path, context):
    value = context
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise KeyError(f"unknown context value: {path}")
        value = value[part]
    return value


def expand_expression(text, context):
    def replace(match):
        return str(lookup(match.group(1), context))
    return re.sub(r"\$\{\{\s*(\S+?)\s*\}\}", replace, text)
