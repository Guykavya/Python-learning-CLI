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
        if not isinstance(content, str):
            raise SandboxError("content must be text")
        if len(content) > self.max_chars:
            raise SandboxError(f"content too long ({len(content)} characters; limit {self.max_chars})")
        target = self.resolve(rel)
        if target == self.root or target.is_dir():
            raise SandboxError(f"{rel!r} is a folder")
        if not target.parent.is_dir():
            raise SandboxError(f"the folder for {rel!r} does not exist; create it first")
        tmp = target.with_name(f".{target.name}.tmp")
        try:
            self.writer(tmp, content)
            os.replace(tmp, target)                 # atomic: readers see the old file or the new one, never half
        except BaseException:
            tmp.unlink(missing_ok=True)             # never leave a half-written temporary file behind
            raise
