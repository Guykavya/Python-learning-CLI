import os
from pathlib import Path

TRASH = ".trash"


class SandboxError(Exception):
    """The request is not allowed or cannot be done. The message is safe to show to the model."""


class PathEscape(SandboxError):
    pass


def default_writer(path, text):
    path.write_text(text, encoding="utf-8")


class Sandbox:
    def __init__(self, root, max_chars=50_000, writer=default_writer):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.max_chars, self.writer = max_chars, writer

    def resolve(self, rel):
        """Your resolve from p003 (given)."""
        if not isinstance(rel, str) or "\x00" in rel:
            raise PathEscape("invalid path")
        if rel.startswith(("/", "\\")) or (len(rel) > 1 and rel[1] == ":"):
            raise PathEscape(f"absolute paths are not allowed: {rel!r}")
        target = (self.root / rel.replace("\\", "/")).resolve()
        try:
            inner = target.relative_to(self.root)
        except ValueError:
            raise PathEscape(f"path {rel!r} is outside the allowed folder") from None
        if inner.parts and inner.parts[0] == TRASH:
            raise PathEscape("the trash folder is not accessible")
        return target

    def write(self, rel, content):
        # TODO: limits and checks first, then write a temporary file with self.writer and os.replace it
        target = self.root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        self.writer(target, content)
