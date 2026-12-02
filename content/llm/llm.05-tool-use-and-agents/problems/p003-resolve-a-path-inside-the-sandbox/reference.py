from pathlib import Path

TRASH = ".trash"


class SandboxError(Exception):
    """The request is not allowed or cannot be done. The message is safe to show to the model."""


class PathEscape(SandboxError):
    pass


class Sandbox:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def resolve(self, rel):
        if not isinstance(rel, str) or "\x00" in rel:
            raise PathEscape("invalid path")
        if rel.startswith(("/", "\\")) or (len(rel) > 1 and rel[1] == ":"):
            raise PathEscape(f"absolute paths are not allowed: {rel!r}")
        clean = rel.replace("\\", "/")                  # a backslash separates folders on Windows: treat it the same everywhere
        target = (self.root / clean).resolve()          # normalises '..' and follows symlinks
        try:
            inner = target.relative_to(self.root)
        except ValueError:
            raise PathEscape(f"path {rel!r} is outside the allowed folder") from None
        if inner.parts and inner.parts[0] == TRASH:
            raise PathEscape("the trash folder is not accessible")
        return target
