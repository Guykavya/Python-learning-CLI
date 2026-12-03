def pip_to_uv(command):
    """Translate a pip-style command line into the matching uv command, or None."""
    parts = command.split()
    if parts[:2] == ["pip", "install"]:
        return "uv add " + " ".join(parts[2:])
    if parts[:2] == ["pip", "install"] and parts[2:3] == ["-r"]:
        return "uv pip install " + " ".join(parts[2:])
    if parts[:2] == ["pip", "uninstall"]:
        return "uv remove " + " ".join(parts[2:])
    if parts == ["pip", "freeze"]:
        return "uv pip freeze"
    if command == "python -m venv":
        return "uv venv"
    return None
