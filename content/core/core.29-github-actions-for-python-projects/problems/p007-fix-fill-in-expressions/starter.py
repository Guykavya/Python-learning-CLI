import re


def lookup(path, context):
    first, _, rest = path.partition(".")
    value = context.get(first, {})
    if rest:
        value = value.get(rest, "")
    return value


def expand_expression(text, context):
    return re.sub(r"\$\{\{ (\S+) \}\}", lambda m: str(lookup(m.group(1), context)), text)
