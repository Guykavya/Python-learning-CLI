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
        p = self.resolve(rel)
        if not p.is_dir():
            raise SandboxError(f"{rel!r} is not a folder")
        return sorted(f"{c.name}/" if c.is_dir() else c.name for c in p.iterdir() if c.name != TRASH)

    def move(self, src, dst):
        a, b = self.resolve(src), self.resolve(dst)
        if not a.exists():
            raise SandboxError(f"{src!r} does not exist")
        if a == self.root:
            raise SandboxError("cannot move the root folder")
        if b.exists():
            raise SandboxError(f"{dst!r} already exists; refusing to overwrite")
        if b == a or a in b.parents:
            raise SandboxError(f"cannot move {src!r} into itself")
        b.parent.mkdir(parents=True, exist_ok=True)
        os.replace(a, b)

    def _manifest(self):
        path = self.root / TRASH / "manifest.jsonl"
        lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
        return [json.loads(line) for line in lines if line.strip()]

    def trash(self, rel):
        p = self.resolve(rel)
        if p == self.root:
            raise SandboxError("cannot trash the root folder")
        if not p.exists():
            raise SandboxError(f"{rel!r} does not exist")
        name = f"{len(self._manifest()) + 1}-{p.name}"           # numbered: unique even for two files called todo.txt
        (self.root / TRASH).mkdir(exist_ok=True)
        os.replace(p, self.root / TRASH / name)
        with (self.root / TRASH / "manifest.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"trash_name": name, "original": self.rel(p)}) + "\n")
        return name

    def restore(self, trash_name):
        for row in self._manifest():
            if row["trash_name"] == trash_name:
                kept = self.root / TRASH / trash_name
                if not kept.exists():
                    raise SandboxError(f"{trash_name!r} was already restored")
                dest = self.resolve(row["original"])
                if dest.exists():
                    raise SandboxError(f"{row['original']!r} already exists; refusing to overwrite")
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.replace(kept, dest)
                return row["original"]
        raise SandboxError(f"no trash entry {trash_name!r}")
