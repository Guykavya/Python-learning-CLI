import re  # noqa: F401


def make_workflow(spec):
    """Build a least-privilege CI workflow dict from a spec (keys, shape and refusals: see the statement)."""
    # TODO: 1) validate: python / os / commands are non-empty lists of strings (python required); no command echoes a secret
    #       2) matrix: {"python": [...]} for one os, {"os": [...], "python": [...]} for several
    #       3) steps: checkout@v5, setup-uv@v6 (enable-cache, python-version), uv sync --locked, then the commands
    #       4) permissions: {"contents": "read"}; return the whole dict
    return {}
