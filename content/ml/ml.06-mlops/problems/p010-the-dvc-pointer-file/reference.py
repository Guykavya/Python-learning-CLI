import hashlib
import pathlib

import yaml


def write_pointer(path):
    """Write path + '.dvc' in DVC's format and return its Path."""
    path = pathlib.Path(path)
    data = path.read_bytes()
    text = f"outs:\n- md5: {hashlib.md5(data).hexdigest()}\n  size: {len(data)}\n  hash: md5\n  path: {path.name}\n"
    pointer = pathlib.Path(str(path) + ".dvc")
    pointer.write_bytes(text.encode("utf-8"))
    return pointer


def read_pointer(dvc_file):
    """Return {'md5': ..., 'size': int, 'path': ...} from a pointer file."""
    with open(dvc_file, encoding="utf-8") as f:
        out = yaml.safe_load(f)["outs"][0]
    return {"md5": out["md5"], "size": int(out["size"]), "path": out["path"]}
