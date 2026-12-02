def write_risk(sandbox, params):
    # TODO: depends on the real state of the folder
    return "write"


def write_preview(sandbox, params):
    # TODO: sizes and the first changed line, from the file as it is now
    return f"write {len(params.content)} characters to {params.path}"
