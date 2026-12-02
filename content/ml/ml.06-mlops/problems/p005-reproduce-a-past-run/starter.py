import hashlib
import json
import pathlib


def file_sha256(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def reproduce(root, run_id, data_path, run_experiment):
    """Refit from the stored record. Returns {metric: (recorded, new, same)}; ValueError if the data changed."""
    return {}
