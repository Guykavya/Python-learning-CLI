import tomllib


def ruff_settings(text):
    """Return (line_length, select, ignore) from the text of a pyproject.toml."""
    data = tomllib.loads(text)
    # TODO: walk down tool -> ruff (and ruff -> lint), tolerating missing tables
    return 88, [], []
