def pip_to_uv(command):
    parts = command.split()
    if parts[:2] == ["pip", "install"]:
        rest = parts[2:]
        if rest[:1] == ["-r"]:
            return "uv pip install " + " ".join(rest)
        return "uv add " + " ".join(rest)
    if parts[:2] == ["pip", "uninstall"]:
        rest = [word for word in parts[2:] if word != "-y"]
        return "uv remove " + " ".join(rest)
    if parts == ["pip", "freeze"]:
        return "uv pip freeze"
    if parts[:3] == ["python", "-m", "venv"]:
        rest = parts[3:]
        if rest in ([], [".venv"]):
            return "uv venv"
        return "uv venv " + " ".join(rest)
    return None
