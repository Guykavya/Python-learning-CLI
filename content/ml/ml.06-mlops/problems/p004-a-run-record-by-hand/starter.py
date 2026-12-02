import contextlib
import datetime as dt
import hashlib
import json
import pathlib
import platform
import shutil
import time


def file_sha256(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


class RunHandle:
    def __init__(self, record, folder):
        self.record, self.folder = record, folder

    def log_metric(self, key, value):
        pass

    def log_artifact(self, path):
        pass


@contextlib.contextmanager
def tracked_run(root, name, params, data_file):
    yield RunHandle({}, pathlib.Path(root))
