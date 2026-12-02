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
        # TODO: refuse every escape (see problem.md), then return the real path inside self.root
        return self.root / rel
