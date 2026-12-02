import hashlib
import pathlib
import shutil


class ContentStore:
    """A content-addressed store: put(file) -> hash, get(hash, dest)."""

    def __init__(self, root):
        self.root = pathlib.Path(root)

    def put(self, path):
        return ""

    def get(self, h, dest):
        pass
