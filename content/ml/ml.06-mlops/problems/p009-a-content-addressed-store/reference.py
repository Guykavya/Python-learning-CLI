import hashlib
import pathlib
import shutil


class ContentStore:
    """A content-addressed store: put(file) -> hash, get(hash, dest)."""

    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def put(self, path):
        h = hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
        target = self.root / h[:2] / h[2:]
        if not target.exists():
            target.parent.mkdir(exist_ok=True)
            shutil.copy(path, target)
        return h

    def get(self, h, dest):
        source = self.root / h[:2] / h[2:]
        if not source.exists():
            raise KeyError(f"no object {h} in the store")
        shutil.copy(source, dest)
