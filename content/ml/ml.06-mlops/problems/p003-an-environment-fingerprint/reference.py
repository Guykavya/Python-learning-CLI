import importlib.metadata
import platform


def env_record(packages):
    """Python version, operating system and the installed version of each package (None if it is missing)."""
    versions = {}
    for name in packages:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return {"python": platform.python_version(), "system": platform.system(), "packages": versions}
