import json
import os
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

    def rel(self, path):
        return path.relative_to(self.root).as_posix() or "."

    def list_dir(self, rel="."):
        # TODO: hide the trash folder
        p = self.resolve(rel)
        return sorted(f"{c.name}/" if c.is_dir() else c.name for c in p.iterdir())

    def move(self, src, dst):
        # TODO: refuse a missing source and an existing destination
        a, b = self.resolve(src), self.resolve(dst)
        b.parent.mkdir(parents=True, exist_ok=True)
        os.replace(a, b)

    def trash(self, rel):
        # TODO: move into .trash with a unique numbered name, record it in .trash/manifest.jsonl, return the name
        raise SandboxError("not written yet")

    def restore(self, trash_name):
        # TODO: put the file back where it was, never overwriting
        raise SandboxError("not written yet")
